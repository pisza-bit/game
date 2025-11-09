Rosemary Island Demo

A small top-down action demo using pygame. The project has been modularized so game systems and entities live in their own files:

- `main.py` — game initialization and main loop
- `entities/` — Player, Enemy, Projectile, ShopItem, pickups
- `systems/` — Weapon and Armor definitions, Shop logic, Game manager, Skills
- `ui/` — HUD rendering
- `utils/` — helper utilities (sprite loading, etc.)

How to run

1. Create and activate a Python 3.10+ environment.
2. Install requirements:

```powershell
pip install -r requirements.txt
```

3. Run the game:

```powershell
python main.py
```

Controls (shop-specific)
- Walk near shop items to see name & price
- Left-click an item to buy it (must have enough coins)
- Right-click an item to lock/unlock it (locked items are kept when rerolling)
- Press R to reroll the shop (cost increases after each reroll)

Notes
- The project is a refactor of an earlier single-file demo. If you want additional separation (e.g., move HUD drawing out of `main.py`) I can do that next.
