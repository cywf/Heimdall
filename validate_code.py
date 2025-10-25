#!/usr/bin/env python3
"""
Code quality validation script for Heimdall project.
Checks for common issues without requiring external linters.
"""

import ast
import os
import sys
from pathlib import Path


def check_python_file(filepath):
    """Check a Python file for basic quality issues."""
    issues = []
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Parse to check syntax
        try:
            tree = ast.parse(content)
        except SyntaxError as e:
            issues.append(f"Syntax error: {e}")
            return issues
        
        # Check for common issues
        lines = content.splitlines()
        
        # Check line lengths (PEP 8 recommends max 79, we'll allow 100)
        for i, line in enumerate(lines, 1):
            if len(line) > 100:
                # Skip lines with URLs or long strings
                if 'http://' not in line and 'https://' not in line and '"""' not in line:
                    issues.append(f"Line {i} exceeds 100 characters ({len(line)} chars)")
        
        # Check for TODO/FIXME comments
        todos = []
        for i, line in enumerate(lines, 1):
            if 'TODO' in line or 'FIXME' in line:
                todos.append(f"Line {i}: {line.strip()}")
        
        if todos:
            issues.append(f"Found {len(todos)} TODO/FIXME comments")
        
        # Count functions and classes
        functions = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
        classes = [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
        
        print(f"\n✓ {filepath}")
        print(f"  Lines: {len(lines)}")
        print(f"  Classes: {len(classes)}")
        print(f"  Functions: {len(functions)}")
        
    except Exception as e:
        issues.append(f"Error reading file: {e}")
    
    return issues


def main():
    """Run validation checks."""
    print("=" * 60)
    print("Heimdall Code Quality Validation")
    print("=" * 60)
    
    # Find all Python files
    python_files = []
    for root, dirs, files in os.walk('.'):
        # Skip .git and __pycache__
        dirs[:] = [d for d in dirs if d not in ['.git', '__pycache__', '.venv', 'venv']]
        for file in files:
            if file.endswith('.py'):
                python_files.append(os.path.join(root, file))
    
    print(f"\nFound {len(python_files)} Python files")
    
    all_issues = {}
    for filepath in sorted(python_files):
        issues = check_python_file(filepath)
        if issues:
            all_issues[filepath] = issues
    
    # Print summary
    print("\n" + "=" * 60)
    print("Summary")
    print("=" * 60)
    
    if all_issues:
        print(f"\n⚠ Found issues in {len(all_issues)} files:\n")
        for filepath, issues in all_issues.items():
            print(f"\n{filepath}:")
            for issue in issues:
                print(f"  - {issue}")
        return 1
    else:
        print("\n✓ All checks passed! No issues found.")
        return 0


if __name__ == "__main__":
    sys.exit(main())
