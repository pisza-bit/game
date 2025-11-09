import pygame
import os

# Resolve assets directory relative to the project root (one level up from utils/)
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
ASSETS_DIR = os.path.join(BASE_DIR, 'assets')


def _candidate_paths(name: str):
    """Yield reasonable candidate file paths for an asset name.

    Accepts: 'shotgun.png', 'assets/shotgun.png', 'weapons/shotgun.png',
    'Shotgun.png', or 'Shotgun' (without extension), etc.
    """
    name = str(name)
    base = os.path.splitext(os.path.basename(name))[0]
    base_snake = base.replace(' ', '_').lower()
    candidates = []

    # Absolute path first
    if os.path.isabs(name):
        candidates.append(name)

    # Relative to project root or assets folder
    candidates += [
        os.path.join(BASE_DIR, name),
        os.path.join(ASSETS_DIR, name),
        os.path.join(ASSETS_DIR, os.path.basename(name)),
        os.path.join(ASSETS_DIR, 'weapons', f"{base}.png"),
        os.path.join(ASSETS_DIR, 'weapons', f"{base_snake}.png"),
        os.path.join(ASSETS_DIR, f"{base}.png"),
        os.path.join(ASSETS_DIR, f"{base_snake}.png"),
    ]

    # Remove duplicates while preserving order
    seen, out = set(), []
    for p in candidates:
        if p not in seen:
            seen.add(p)
            out.append(p)
    return out


def load_sprite(name, fallback_color=(255, 255, 255), is_weapon=False):
    """Load a sprite safely with multiple path fallbacks and scaling.

    Returns a pygame.Surface, scaled appropriately.
    If file not found, creates a simple fallback shape.
    """
    paths = _candidate_paths(name)
    chosen = next((p for p in paths if os.path.exists(p)), None)

    if not chosen:
        # Try as-is in case the user provided a valid relative path
        if os.path.exists(name):
            chosen = name

    surf = None
    if chosen:
        try:
            surf = pygame.image.load(chosen).convert_alpha()
        except Exception as e:
            print(f"⚠️ Failed to load sprite from '{chosen}': {e}")

    if surf is not None:
        # Scale according to type
        if not is_weapon:
            # Player / enemy sprite
            surf = pygame.transform.smoothscale(surf, (96, 96))
        else:
            # Weapon sprite (preserve aspect ratio, max 72px)
            w, h = surf.get_size()
            max_size = 72
            if max(w, h) > max_size:
                if w > h:
                    new_w, new_h = max_size, int(h * (max_size / w))
                else:
                    new_h, new_w = max_size, int(w * (max_size / h))
                surf = pygame.transform.smoothscale(surf, (new_w, new_h))
        return surf

    # 🔄 Fallback if no file could be loaded
    print(f"⚠️ load_sprite: Missing sprite '{name}' — using fallback.")
    if is_weapon:
        s = pygame.Surface((24, 8), pygame.SRCALPHA)
        pygame.draw.rect(s, fallback_color, s.get_rect())
        return s
    else:
        s = pygame.Surface((64, 64), pygame.SRCALPHA)
        pygame.draw.rect(s, fallback_color, s.get_rect(), border_radius=6)
        pygame.draw.rect(s, (0, 0, 0), pygame.Rect(12, 12, 8, 8))
        pygame.draw.rect(s, (0, 0, 0), pygame.Rect(28, 12, 8, 8))
        return s
