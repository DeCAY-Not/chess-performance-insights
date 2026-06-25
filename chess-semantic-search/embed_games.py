import os
import requests
import chromadb
from google import genai
from dotenv import load_dotenv

load_dotenv()
# The new SDK automatically finds your GEMINI_API_KEY in the .env file!
client = genai.Client()

print("🧠 Connecting to Local ChromaDB...")
chroma_client = chromadb.PersistentClient(path="./chess_vector_db")
collection = chroma_client.get_or_create_collection(name="gemini_chess_history")

def get_chess_games(username, year, month):
    print(f"📡 Fetching matches for {username} ({month}-{year})...")
    url = f"https://api.chess.com/pub/player/{username}/games/{year}/{month:02d}"
    headers = {"User-Agent": "ChessSemanticBot/1.0 (Contact: decay4796@gmail.com)"}
    response = requests.get(url, headers=headers)
    
    if response.status_code != 200:
        print(f"❌ Failed to fetch data. Error code: {response.status_code}")
        return []
        
    return response.json().get("games", [])

def build_vector_database():
    games = get_chess_games("DeCay-Not", 2026, 6)
    print(f"✅ Loaded {len(games)} matches. Starting Gemini embedding process...")

    for index, game in enumerate(games):
        if "pgn" not in game: 
            continue
            
        white = game["white"]["username"]
        black = game["black"]["username"]
        
        if white.lower() == "decay-not":
            my_color = "White"
            result = game["white"]["result"]
        else:
            my_color = "Black"
            result = game["black"]["result"]
            
        moves = game["pgn"].split("\n\n")[-1].replace('\n', ' ')
        time_class = game.get("time_class", "unknown")
        
        # Structure the descriptive text string for the embedding model
        semantic_text = (
            f"Chess match. I played as {my_color} in a {time_class} game. "
            f"My opponent was {white if my_color == 'Black' else black}. "
            f"The result of the game was a {result}. "
            f"Here are the exact moves played: {moves}"
        )
        
        # Use the NEW SDK syntax to generate the embedding
        embed_response = client.models.embed_content(
            model="embedding-001",  
            contents=semantic_text
        )
        
        # Extract the list of numbers
        embedding = embed_response.embeddings[0].values
        
        # Add cleanly to local vector DB store
        collection.add(
            ids=[f"game_{index}"],
            embeddings=[embedding],
            documents=[semantic_text],
            metadatas=[{
                "url": game.get("url", "No URL"), 
                "result": str(result),
                "color": my_color
            }]
        )
        
        if (index + 1) % 10 == 0:
            print(f"⏳ Embedded and stored {index + 1} games...")

    print("\n💾 SUCCESS! All matches are fully embedded and securely stored inside ChromaDB!")

if __name__ == "__main__":
    build_vector_database()