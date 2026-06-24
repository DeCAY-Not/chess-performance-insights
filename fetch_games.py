import os
import requests
import json
from fpdf import FPDF

def fetch_player_games(username, year, month):
    print(f"📡 Fetching matches for {username} ({month}-{year})...")
    
    url = f"https://api.chess.com/pub/player/{username}/games/{year}/{month:02d}"
    headers = {
        "User-Agent": "ChessInsightBot/1.0 (Contact: decay4796@gmail.com)"
    }
    
    response = requests.get(url, headers=headers)
    
    if response.status_code != 200:
        print(f"❌ Failed to fetch data. Error code: {response.status_code}")
        return None
        
    games_data = response.json().get("games", [])
    print(f"✅ Successfully retrieved {len(games_data)} games!")
    return games_data

def structure_game_data(games_data, username):
    compiled_history = []
    
    for game in games_data:
        if "pgn" not in game:
            continue
            
        white = game["white"]
        black = game["black"]
        
        if white["username"].lower() == username.lower():
            my_color = "White"
            my_rating = white["rating"]
            opponent_rating = black["rating"]
            result = white["result"]
        else:
            my_color = "Black"
            my_rating = black["rating"]
            opponent_rating = white["rating"]
            result = black["result"]
            
        pgn_text = game["pgn"]
        moves_only = pgn_text.split("\n\n")[-1] 
        
        game_summary = {
            "time_class": game.get("time_class"), 
            "my_color": my_color,
            "my_rating": my_rating,
            "opponent_rating": opponent_rating,
            "game_result": result, 
            "moves": moves_only
        }
        compiled_history.append(game_summary)
        
    return compiled_history

def save_as_pdf(compiled_data, output_file):
    print("📄 Generating PDF...")
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    
    # Title
    pdf.set_font("Helvetica", style="B", size=16)
    pdf.cell(0, 10, "Chess Performance History", new_x="LMARGIN", new_y="NEXT", align='C')
    pdf.ln(5)
    
    for index, game in enumerate(compiled_data, 1):
        # Force the text cursor to reset to the left margin for each game
        pdf.set_x(15) 
        
        header_text = f"Game {index} | Played as: {game['my_color']} | Time: {game['time_class']} | Result: {game['game_result']}"
        ratings_text = f"My Rating: {game['my_rating']} | Opponent: {game['opponent_rating']}"
        
        # Strip out any strange Unicode characters that fpdf2 can't render
        safe_moves = game['moves'].encode('latin-1', 'replace').decode('latin-1')
        
        # Using pdf.write instead of multi_cell for safer wrapping
        pdf.set_font("Helvetica", style="B", size=12)
        pdf.write(8, header_text + "\n")
        
        pdf.set_font("Helvetica", style="I", size=11)
        pdf.write(8, ratings_text + "\n")
        
        pdf.set_font("Helvetica", size=10)
        pdf.write(6, f"Moves:\n{safe_moves}\n\n")

    pdf.output(output_file)

if __name__ == "__main__":
    # Ensure this is your actual username
    CHESS_USERNAME = "DeCay-Not" 
    YEAR = 2026
    MONTH = 6 
    
    raw_games = fetch_player_games(CHESS_USERNAME, YEAR, MONTH)
    
    if raw_games:
        structured_log = structure_game_data(raw_games, CHESS_USERNAME)
        
        os.makedirs("outputs", exist_ok=True)
        
        # Save as JSON (optional, but good for raw data backup)
        json_file = "outputs/chess_compiled_history.json"
        with open(json_file, "w", encoding="utf-8") as f:
            json.dump(structured_log, f, indent=4)
            
        # Save as PDF
        pdf_file = "outputs/chess_compiled_history.pdf"
        save_as_pdf(structured_log, pdf_file)
            
        print(f"💾 All done! Your PDF is saved at: {pdf_file}")