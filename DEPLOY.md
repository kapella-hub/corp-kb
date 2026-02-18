# 🚀 Deploy to GitHub

Your code is ready and committed locally. Here's how to push to GitHub:

## Option 1: Using GitHub Web (Easiest)

1. Go to https://github.com/new
2. Repository name: `corp-kb`
3. Description: `Corporate Knowledge Base - Semantic search hackathon demo`
4. Make it **Public**
5. **DO NOT** initialize with README (we already have one)
6. Click **Create repository**

Then run:
```bash
cd /data/.openclaw/workspace/corp-kb
git remote set-url origin https://github.com/kapella-hub/corp-kb.git
git push -u origin main
```

## Option 2: Using GitHub CLI

First, authenticate:
```bash
gh auth login
```

Then create and push:
```bash
cd /data/.openclaw/workspace/corp-kb
gh repo create corp-kb --public --source=. --push
```

## What's Committed

✅ All code files
✅ Enhanced Streamlit UI with gradient styling
✅ README with full documentation
✅ Sample data
✅ Quick start scripts

## Ready to Demo

Once pushed, your teammates can:

```bash
git clone https://github.com/kapella-hub/corp-kb
cd corp-kb
./run.sh
```

And they're live in 60 seconds! 🎉
