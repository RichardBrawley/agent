#!/bin/bash
# Script to create submission zip file for the take-home exercise

echo "Creating submission package..."

# Define the submission zip filename
SUBMISSION_FILE="spacex_agent_submission.zip"

# Remove old submission if it exists
if [ -f "$SUBMISSION_FILE" ]; then
    echo "Removing old submission file..."
    rm "$SUBMISSION_FILE"
fi

# Create the zip file with all necessary files
echo "Packaging files..."
zip -r "$SUBMISSION_FILE" \
    main.py \
    agent/ \
    tools/ \
    tests/ \
    requirements.txt \
    .env \
    .env.sample \
    README.md \
    .gitignore \
    -x "**/__pycache__/*" \
    -x "**/*.pyc" \
    -x "**/.pytest_cache/*" \
    -x "**/.venv/*" \
    -x "**/venv/*"

echo ""
echo "✓ Submission package created: $SUBMISSION_FILE"
echo ""
echo "Contents:"
unzip -l "$SUBMISSION_FILE"
echo ""
echo "Ready to submit!"

