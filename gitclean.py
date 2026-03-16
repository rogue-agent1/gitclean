#!/usr/bin/env python3
"""gitclean - Clean up git repos: prune branches, find large files, show stats. Zero deps."""
import subprocess, sys, os, re

def run(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return r.stdout.strip()

def cmd_branches(args):
    """List merged branches safe to delete."""
    current = run("git branch --show-current")
    merged = run("git branch --merged").splitlines()
    stale = []
    protected = {"main","master","develop","dev","staging","production"}
    
    for b in merged:
        b = b.strip().lstrip("* ")
        if b == current or b in protected: continue
        stale.append(b)
    
    if not stale:
        print("✅ No merged branches to clean"); return
    
    print(f"🗑️  {len(stale)} merged branch(es) (safe to delete):\n")
    for b in stale:
        last = run(f"git log -1 --format='%ar' {b}")
        print(f"  • {b} ({last})")
    
    if "--delete" in args:
        for b in stale:
            run(f"git branch -d {b}")
            print(f"  ✅ Deleted {b}")
    else:
        print(f"\nRun with --delete to remove them")

def cmd_large(args):
    """Find largest files in git history."""
    count = 20
    for i, a in enumerate(args):
        if a == "-n" and i+1 < len(args): count = int(args[i+1])
    
    # List all objects with sizes
    out = run("git rev-list --objects --all | git cat-file --batch-check='%(objecttype) %(objectname) %(objectsize) %(rest)' | grep '^blob'")
    if not out:
        print("No blobs found"); return
    
    blobs = []
    for line in out.splitlines():
        parts = line.split(None, 3)
        if len(parts) >= 4:
            size = int(parts[2])
            name = parts[3]
            blobs.append((size, name))
    
    blobs.sort(reverse=True)
    
    print(f"📦 Top {count} largest files in git history:\n")
    for size, name in blobs[:count]:
        if size >= 1048576: fmt = f"{size/1048576:.1f}MB"
        elif size >= 1024: fmt = f"{size/1024:.1f}KB"
        else: fmt = f"{size}B"
        print(f"  {fmt:>10s}  {name}")

def cmd_stats(args):
    """Repository statistics."""
    commits = run("git rev-list --count HEAD")
    branches = len(run("git branch").splitlines())
    tags = len(run("git tag").splitlines()) if run("git tag") else 0
    authors = run("git shortlog -sn --no-merges HEAD")
    first = run("git log --reverse --format='%aI' | head -1")
    last = run("git log -1 --format='%aI'")
    size = run("du -sh .git | cut -f1")
    
    print("📊 Repository Stats\n")
    print(f"  Commits:   {commits}")
    print(f"  Branches:  {branches}")
    print(f"  Tags:      {tags}")
    print(f"  .git size: {size}")
    print(f"  First:     {first[:10] if first else '?'}")
    print(f"  Latest:    {last[:10] if last else '?'}")
    
    if authors:
        print("\n  Top contributors:")
        for line in authors.splitlines()[:5]:
            print(f"    {line.strip()}")

def cmd_gc(args):
    """Run git garbage collection."""
    print("🧹 Running git gc...")
    before = run("du -sh .git | cut -f1")
    run("git gc --aggressive --prune=now")
    after = run("du -sh .git | cut -f1")
    print(f"  Before: {before}")
    print(f"  After:  {after}")

CMDS = {"branches":cmd_branches,"br":cmd_branches,"large":cmd_large,"lg":cmd_large,
        "stats":cmd_stats,"st":cmd_stats,"gc":cmd_gc}

if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0] in ("-h","--help"):
        print("gitclean - Git repo cleanup tool")
        print("Commands: branches [--delete], large [-n 20], stats, gc")
        sys.exit(0)
    cmd = args[0]
    if cmd not in CMDS: print(f"Unknown: {cmd}"); sys.exit(1)
    CMDS[cmd](args[1:])
