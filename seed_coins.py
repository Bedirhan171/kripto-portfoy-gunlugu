from app import create_app, db
from app.models import Coin

app = create_app()

def seed_coins():
    with app.app_context():
        coins = [
            {"symbol": "BTC", "name": "Bitcoin"},
            {"symbol": "ETH", "name": "Ethereum"},
            {"symbol": "SOL", "name": "Solana"},
            {"symbol": "IO.NET", "name": "IO.NET"},
            {"symbol": "XRP", "name": "Ripple"}
        ]
        
        for c in coins:
            exists = Coin.query.filter_by(symbol=c["symbol"]).first()
            if not exists:
                new_coin = Coin(symbol=c["symbol"], name=c["name"])
                db.session.add(new_coin)
                
        db.session.commit()
        print("Coins seeded successfully.")

if __name__ == "__main__":
    seed_coins()
