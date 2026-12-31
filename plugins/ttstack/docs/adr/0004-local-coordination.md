# Keep coordination local to one repository

A change in one repository can depend on an unpublished change in another.
Keep one parent-owned record per effort in the coordinating repository's
Git common directory so linked worktrees share decisions without publishing
private findings. Recovery on another machine requires that record and the
retained artifacts.

The record can lag behind a successful push. Reconcile it with Git and
GitHub before retrying. Compare the reviewed tree with the commit before
push, then check the PR head and base separately. Identical file contents
alone cannot establish which changes a PR includes.
