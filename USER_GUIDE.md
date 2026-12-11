# PrepMate User Guide

## Introduction

PrepMate is a conversational placement preparation resource finder that helps students discover curated learning resources based on career goals, preferred skills, preparation timelines, and resource difficulty levels.

## System Requirements

- Python 3.12.10 (tested on Windows; other versions not verified)
- Internet connection during first launch for downloading the embedding model
- Streamlit-compatible environment

## Installation

1. Clone or download the project repository.
2. Create a virtual environment.

Windows Command Prompt (from the project folder):

```bat
python -m venv .venv
.venv\Scripts\activate.bat
```

For PowerShell, use `.venv\Scripts\Activate.ps1` instead.

3. Install required dependencies:

```bat
python -m pip install -r requirements.txt
```

## Running the Application

Launch the application using:

```bat
python -m streamlit run app.py
```

The application will open in your default browser.

## Using Profile ID

1. Enter a Profile ID in the sidebar.
2. Use the same Profile ID in future sessions.
3. Saved profile preferences can be reused across sessions. The visible chat transcript is session-based; restoration of the full transcript is not guaranteed.

Example:

yaswanthi_demo

## Entering Queries

Users can interact using natural language.

Examples:

- I am preparing for a Data Scientist role.
- I prefer Python and Machine Learning.
- Suggest SQL interview preparation resources.
- Recommend advanced machine learning courses.

## Understanding Recommendations

Each recommendation displays:

- Resource title
- Category
- Difficulty level
- Description
- Resource link

Click the provided link to access the learning resource.

## Viewing Saved Profile Information

Expand:

Inspect saved profile (L5 memory)

to view stored profile preferences retrieved from the SQLite database.

## Example Interaction

User:
I am preparing for a Data Scientist role.

Assistant:
Displays relevant resources from the curated catalogue.

User:
I have only 3 months.

Assistant:
May use the saved role and preparation timeline to select resources; results depend on the supported query patterns.

## Troubleshooting

Issue: Application does not start
Solution: Verify dependencies are installed using requirements.txt.

Issue: Retrieval engine error
Solution: Check internet connectivity during first launch.

Issue: No recommendations returned
Solution: Verify the topic exists in the catalog. Try a direct query such as `Recommend Machine Learning resources`.

## Local UI Review and Known Limitations

- Verified application launch, profile display and resource recommendations using Python 3.12.10.
- FAISS 1.11.0 and PyTorch 2.9.1+cpu imported successfully in the tested environment. Windows Application Control initially blocked some native libraries; consult Windows Security guidance rather than disabling protection as a routine installation step.
- Queries containing `for beginners` or `suitable learning resources` were incorrectly interpreted as topics in the observed session.
- `Show me more.` returned some previously displayed Python resources and shifted away from the preceding Machine Learning topic. Context retention and duplicate exclusion require further backend review.
- Automated test results have not been verified in this review.

## Privacy Notice

Use only non-sensitive Profile IDs. Profile information is stored locally in SQLite and should not contain confidential personal information.
