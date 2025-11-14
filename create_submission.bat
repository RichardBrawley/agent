@echo off
REM Script to create submission zip file for the take-home exercise (Windows)

echo Creating submission package...

REM Define the submission zip filename
set SUBMISSION_FILE=spacex_agent_submission.zip

REM Remove old submission if it exists
if exist %SUBMISSION_FILE% (
    echo Removing old submission file...
    del %SUBMISSION_FILE%
)

REM Create the zip file with all necessary files
echo Packaging files...
powershell -Command "Compress-Archive -Path main.py,agent,tools,tests,requirements.txt,.env,.env.sample,README.md,.gitignore -DestinationPath %SUBMISSION_FILE% -Force"

echo.
echo ✓ Submission package created: %SUBMISSION_FILE%
echo.
echo Ready to submit!
pause

