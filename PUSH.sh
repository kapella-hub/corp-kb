#!/bin/bash
# Run these commands to create GitHub repo and push

echo "Creating GitHub repo..."
gh repo create corp-kb --public --source=. --remote=origin --push

# Or manually:
# 1. Go to https://github.com/new
# 2. Create repo named "corp-kb"
# 3. Then run:
#    git branch -M main
#    git remote add origin https://github.com/kapella-hub/corp-kb.git
#    git push -u origin main
