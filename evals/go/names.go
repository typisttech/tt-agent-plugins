// Report one syntactic observation about a Go fixture.
package main

import (
	"fmt"
	"go/ast"
	"go/parser"
	"go/token"
	"os"
	"strings"
	"unicode"
	"unicode/utf8"
)

func scenario(name, prefix string) bool {
	suffix, found := strings.CutPrefix(name, prefix+"_")
	first, _ := utf8.DecodeRuneInString(suffix)
	return found && unicode.IsUpper(first) && !strings.Contains(suffix, "_")
}

func params(fn *ast.FuncDecl) []string {
	var names []string
	for _, field := range fn.Type.Params.List {
		for _, name := range field.Names {
			names = append(names, name.Name)
		}
	}
	return names
}

func outgoing(body *ast.BlockStmt) bool {
	found := map[string]bool{}
	ast.Inspect(body, func(n ast.Node) bool {
		var lhs ast.Expr
		var rhs []ast.Expr
		switch n := n.(type) {
		case *ast.AssignStmt:
			lhs, rhs = n.Lhs[0], n.Rhs
		case *ast.ValueSpec:
			lhs, rhs = n.Names[0], n.Values
		case *ast.FuncLit:
			return false
		}
		if len(rhs) == 1 {
			id, _ := lhs.(*ast.Ident)
			call, _ := rhs[0].(*ast.CallExpr)
			if id != nil && call != nil {
				if sel, ok := call.Fun.(*ast.SelectorExpr); ok {
					found[id.Name+"."+sel.Sel.Name] = true
				}
			}
		}
		return true
	})
	return found["req.NewRequestWithContext"] && found["resp.Do"]
}

func matches(fn *ast.FuncDecl, key string) bool {
	if fn.Recv != nil || fn.Body == nil {
		return false
	}
	name := fn.Name.Name
	p := params(fn)
	switch key {
	case "srv", "src", "dst", "source", "destination":
		pos := map[string]int{"srv": 0, "src": 1, "dst": 2, "source": 1, "destination": 2}
		return name == "transfer" && len(p) == 3 && p[pos[key]] == key
	case "incoming":
		return name == "proxy" && len(p) == 2 && p[0] == "w" && p[1] == "r"
	case "outgoing":
		return name == "proxy" && outgoing(fn.Body)
	}
	if fn.Type.Params.NumFields() != 1 || fn.Type.Results != nil {
		return false
	}
	ptr, ok := fn.Type.Params.List[0].Type.(*ast.StarExpr)
	if !ok {
		return false
	}
	typ, ok := ptr.X.(*ast.SelectorExpr)
	if !ok || typ.Sel.Name != "T" {
		return false
	}
	if strings.HasSuffix(key, "_scenario") {
		return scenario(name, strings.TrimSuffix(key, "_scenario"))
	}
	return name == key
}

func main() {
	key, files := os.Args[1], os.Args[2:]
	for _, path := range files {
		file, err := parser.ParseFile(token.NewFileSet(), path, nil, parser.SkipObjectResolution)
		if err != nil {
			continue
		}
		for _, decl := range file.Decls {
			if fn, ok := decl.(*ast.FuncDecl); ok && matches(fn, key) {
				fmt.Println(true)
				return
			}
		}
	}
	fmt.Println(false)
}
