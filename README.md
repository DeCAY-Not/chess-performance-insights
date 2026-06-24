# Chess Performance Insights ♟️

A Python automation pipeline that fetches multiple past matches from Chess.com's public API, parses the game metadata (ratings, results, color), and compiles your entire monthly match history into a single, clean PDF report. 

This project bypasses premium chess review walls by allowing you to feed your entire structured portfolio into an LLM for holistic performance analytics, pattern spotting, and coaching insights.

## Features
* Automated Portfolio Sync: Pulls down complete historical data directly from Chess.com endpoints without requiring complex API authentication keys.
* Streamlined Text Compiling: Filters raw PGN architecture down to the exact variables required for analysis (Opponent Rating, Your Rating, Play Variant, Move Orders).
* Sanitized PDF Generation: Implements bulletproof text-wrapping via fpdf2 that cleans out problematic Unicode tokens to generate a clean local layout.

## Setup Instructions
1. Clone this repository to your local machine.
2. Create and activate a virtual environment:
   python -m venv env
   .\env\Scripts\Activate.ps1
3. Install the required dependencies:
   pip install -r requirements.txt

## How to Run
1. Open fetch_games.py and modify CHESS_USERNAME, YEAR, and MONTH at the bottom of the file to target your specific account profile.
2. Ensure your virtual environment is active and run the command:
   python fetch_games.py

The script will download your historical logs and generate a clean document named chess_compiled_history.pdf within the outputs/ directory.

## Getting Your AI Review
Once your PDF is generated, upload it into Gemini along with this analysis prompt:

You are an elite chess coach and data scientist. Attached is a PDF containing a log of my multi-match history from Chess.com. Review my performance holistically across all games and give me a comprehensive review. Specifically point out:
1. My win/loss ratios categorized by opponent ratings (Do I choke against lower ratings? Do I punch above my weight class?).
2. An analysis of my moves: Look at the move lengths and game results to deduce where I am likely making critical mistakes. Do my losses happen early (opening blunders), or do I misplay converting a winning endgame?
3. Provide 3 high-impact actionable themes I need to study based entirely on these trends.