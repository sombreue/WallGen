#!/usr/bin/env python3
"""
ASCII Wallpaper Generator
Linux Mint / Python 3 / Pillow

Coloque uma imagem em input/ e execute:
    python main.py

O resultado será salvo em output/wallpaper.png.
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
import sys

# ============================================================
# CONFIGURAÇÕES PRINCIPAIS: edite esta seção quando quiser
# ============================================================

WIDTH = 1440
HEIGHT = 2560

# Quantidade de caracteres na horizontal.
# Mais caracteres = mais detalhes, mas caracteres menores.
COLUMNS = 180

# Ajuste do contraste da imagem antes da conversão.
CONTRAST = 1.35

# Brilho: 1.0 = normal; acima de 1 clareia; abaixo de 1 escurece.
BRIGHTNESS = 1.05

# Paleta personalizada: do tom mais escuro ao mais claro.
# Você pode adicionar, remover ou trocar cores HEX.
PALETTE = [
    "#14220A",
    "#365D12",
    "#6F9E1D",
    "#B7F731",
    "#E8FFC0",
]

BACKGROUND = "#050704"

# Caracteres usados do menos preenchido ao mais preenchido.
# Não remova o espaço inicial: ele representa áreas escuras.
CHARACTERS = " .:-=+*#%@"

# Caminhos do projeto.
ROOT = Path(__file__).resolve().parent
INPUT_DIR = ROOT / "input"
OUTPUT_DIR = ROOT / "output"
OUTPUT_FILE = OUTPUT_DIR / "wallpaper.png"

# ============================================================
# FUNÇÕES
# ============================================================


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    value = value.strip().lstrip("#")
    if len(value) != 6:
        raise ValueError(f"Cor HEX inválida: {value}")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def interpolate_palette(palette: list[str], amount: float) -> tuple[int, int, int]:
    """Retorna uma cor interpolada na paleta, para amount entre 0 e 1."""
    colors = [hex_to_rgb(color) for color in palette]
    if len(colors) == 1:
        return colors[0]

    amount = max(0.0, min(1.0, amount))
    position = amount * (len(colors) - 1)
    left = int(position)
    right = min(left + 1, len(colors) - 1)
    fraction = position - left

    return tuple(
        round(colors[left][channel] * (1 - fraction) +
              colors[right][channel] * fraction)
        for channel in range(3)
    )


def find_input_image() -> Path:
    supported = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}
    files = sorted(
        path for path in INPUT_DIR.iterdir()
        if path.is_file() and path.suffix.lower() in supported
    )

    if not files:
        raise FileNotFoundError(
            "Nenhuma imagem encontrada em input/. "
            "Coloque uma imagem PNG, JPG ou WEBP nessa pasta."
        )

    if len(files) > 1:
        print("Mais de uma imagem encontrada:")
        for index, path in enumerate(files, start=1):
            print(f"  {index}. {path.name}")
        choice = input("Digite o número da imagem que deseja usar: ").strip()
        if not choice.isdigit() or not 1 <= int(choice) <= len(files):
            raise ValueError("Escolha inválida.")
        return files[int(choice) - 1]

    return files[0]


def load_font(size: int) -> ImageFont.FreeTypeFont:
    """Procura uma fonte monoespaçada; usa alternativas se necessário."""
    candidates = [
        "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf",
        "/usr/share/fonts/truetype/jetbrainsmono/JetBrainsMono-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
    ]

    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size=size)

    # Pillow inclui uma fonte padrão, mas ela não é ideal para ASCII.
    print("Aviso: fonte monoespaçada não encontrada. Usando fonte padrão.")
    return ImageFont.load_default()


def prepare_image(path: Path, columns: int, font: ImageFont.FreeTypeFont) -> Image.Image:
    """Abre, orienta e ajusta a imagem à proporção da grade ASCII."""
    source = Image.open(path)
    source = ImageOps.exif_transpose(source).convert("RGB")

    font_box = font.getbbox("M")
    cell_width = max(1, font.getlength("M"))
    cell_height = max(1, font_box[3] - font_box[1])

    rows = max(1, round(HEIGHT / cell_height))
    target_ratio = (columns * cell_width) / (rows * cell_height)

    # Mantém o personagem inteiro dentro da composição, sem cortar.
    source_ratio = source.width / source.height
    if source_ratio > target_ratio:
        new_height = HEIGHT
        new_width = round(new_height * source_ratio)
    else:
        new_width = WIDTH
        new_height = round(new_width / source_ratio)

    # A imagem é reduzida para a proporção da grade ASCII.
    # O enquadramento final usa contain para não cortar o personagem.
    resized = ImageOps.contain(source, (columns, rows), method=Image.Resampling.LANCZOS)
    canvas = Image.new("L", (columns, rows), color=0)
    gray = ImageOps.grayscale(resized)

    x = (columns - gray.width) // 2
    y = (rows - gray.height) // 2
    canvas.paste(gray, (x, y))
    return canvas


def render_ascii(gray_image: Image.Image, font: ImageFont.FreeTypeFont) -> Image.Image:
    draw_probe = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    bbox = draw_probe.textbbox((0, 0), "M", font=font)
    cell_width = max(1, round(font.getlength("M")))
    cell_height = max(1, bbox[3] - bbox[1])

    rows = gray_image.height
    columns = gray_image.width

    # Ajusta a fonte para ocupar exatamente o tamanho final solicitado.
    output = Image.new("RGB", (WIDTH, HEIGHT), hex_to_rgb(BACKGROUND))
    draw = ImageDraw.Draw(output)

    total_grid_width = columns * cell_width
    total_grid_height = rows * cell_height
    offset_x = max(0, (WIDTH - total_grid_width) // 2)
    offset_y = max(0, (HEIGHT - total_grid_height) // 2)

    chars = CHARACTERS
    max_index = len(chars) - 1

    for y in range(rows):
        for x in range(columns):
            brightness = gray_image.getpixel((x, y)) / 255.0
            # Corrige contraste e brilho sem depender de bibliotecas externas.
            brightness = max(0.0, min(1.0, (brightness - 0.5) * CONTRAST + 0.5))
            brightness = max(0.0, min(1.0, brightness * BRIGHTNESS))

            char_index = round(brightness * max_index)
            character = chars[char_index]

            if character == " ":
                continue

            color = interpolate_palette(PALETTE, brightness)
            px = offset_x + x * cell_width
            py = offset_y + y * cell_height - bbox[1]
            draw.text((px, py), character, font=font, fill=color)

    return output


def main() -> int:
    INPUT_DIR.mkdir(exist_ok=True)
    OUTPUT_DIR.mkdir(exist_ok=True)

    try:
        image_path = find_input_image()
        font_size = max(8, round(HEIGHT / 185))
        font = load_font(font_size)

        print(f"Imagem: {image_path.name}")
        print("Convertendo para ASCII...")

        gray = prepare_image(image_path, COLUMNS, font)
        wallpaper = render_ascii(gray, font)
        wallpaper.save(OUTPUT_FILE, format="PNG", optimize=True)

        print(f"\nConcluído: {OUTPUT_FILE}")
        print(f"Resolução: {WIDTH} × {HEIGHT}")
        print(f"Grade ASCII: {COLUMNS} × {gray.height} caracteres")
        return 0

    except Exception as error:
        print(f"\nErro: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
