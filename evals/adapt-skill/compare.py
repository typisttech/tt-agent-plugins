"""Prepare matched Adapt Skill revisions. Only an explicit fresh() starts jobs."""

import io
import json
import shutil
import subprocess
import sys
import tarfile
from contextlib import ExitStack, contextmanager
from datetime import UTC, datetime
from pathlib import Path
from tempfile import mkdtemp
from uuid import uuid4

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PACKAGE = "plugins/adapt-skill"
sys.path.insert(0, str(REPO / PACKAGE / "skills/benchmark-skill/scripts"))

import benchmark as b
from benchmark_archive import _read, _study_path, _write_study
from benchmark_batches import Batches
from benchmark_tree import tree
from planning import freeze_case


def _revision(repo, revision, staging):
    def git(*args):
        return subprocess.check_output(["git", "-C", repo, *args], stderr=subprocess.DEVNULL)

    commit = git("rev-parse", "--verify", "--end-of-options", revision + "^{commit}").decode().strip()
    folder = staging / commit
    if not folder.exists():
        data = git("archive", "--format=tar", commit, "--", PACKAGE)
        with tarfile.open(fileobj=io.BytesIO(data)) as archive:
            for entry in archive:
                if not (entry.isfile() or entry.isdir()):
                    raise ValueError("use regular files and directories in Git variants")
                archive.extract(entry, folder, filter="data")
    return folder / PACKAGE


def _publish(source, target, benchmark, variants):
    """Keep the original run ID and bytes. Publish completion only after verification."""
    marker = source / "complete.json"
    files = tree(source)
    completion = None
    if marker.exists():
        completion = marker.read_bytes()
        original = _read(source, benchmark)
        if original is None or original[0] != b.digest(completion):
            raise ValueError("invalid original archive")
        files.pop("complete.json")
    shutil.copytree(source, target, dirs_exist_ok=True,
                    ignore=lambda path, names: {"complete.json"} if Path(path) == source else set())
    if tree(target) != files:
        raise ValueError("project evidence differs from staged run")
    if completion is not None:
        with (target / marker.name).open("xb") as stream:
            stream.write(completion)
        study = json.loads(_study_path(source).read_bytes())
        study["commits"] = {
            label: paths[0].parents[1].name for label, paths in variants.items() if paths
        }
        _write_study(target, study)


@contextmanager
def comparison(revisions, cases, pairs, *, validate, budget, repetitions=None,
               freeze=freeze_case, evaluator="human", manual=None, judge=None,
               judge_model=None, judge_effort=None, environments=None, controls=None,
               workers=4, per_model=None, timeout=900,
               allowance=5, repo=REPO, runs=HERE / "runs"):
    """Yield a plan and a prepared benchmark with bound execution limits."""
    batches = Batches(budget, workers=workers, per_model=per_model, allowance=allowance)
    cases = tuple(cases)
    if len(set(cases)) != len(cases) or len(revisions) < 2:
        raise ValueError("provide unique cases and at least two variants")
    run_id = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ-") + uuid4().hex[:12]
    target = Path(runs).resolve() / run_id
    with ExitStack() as cleanup:
        staging = Path(mkdtemp())
        cleanup.callback(shutil.rmtree, staging)
        root = staging / run_id
        variants = {label: () if revision is None else (_revision(repo, revision, staging),)
                    for label, revision in revisions.items()}
        settings = {}
        if judge_model is not None or judge_effort is not None:
            settings = {"judge_model": judge_model, "judge_effort": judge_effort}
        frozen = {key: freeze(b, root, key, evaluator, **settings) for key in cases}
        plan = b.Plan(root, frozen, variants, tuple(pairs), repetitions or {},
                      environments=environments or {}, controls=controls or {},
                      validate=validate, manual=manual, judge=judge, timeout=timeout)
        target.mkdir(parents=True)
        try:
            benchmark = b.prepare(plan, runs=target.parent, batches=batches, source_root=staging)
            yield plan, benchmark
        finally:
            if not (root / "started").exists():
                target.rmdir()
            else:
                try:
                    _publish(root, target, benchmark, variants)
                except BaseException as exc:
                    cleanup.pop_all()
                    message = f"Publication failed. Native evidence retained at {root}"
                    if isinstance(exc, Exception):
                        raise RuntimeError(message) from exc
                    exc.add_note(message)
                    raise
