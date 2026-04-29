@echo off
echo Adding changes to git...
git add .

echo Committing changes...
git commit -m "Auto-commit: risk and fraud detection project changes"

echo Pushing changes to GitHub...
git push origin main

echo Done!
pause
