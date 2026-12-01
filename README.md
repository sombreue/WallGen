# ASCII Wallpaper Generator

ASCII wallpaper generator 

Fun fact: i made this bc i couldn't find any good wallpaper for my portrait monitor.
## 1. Preparation

On debian based distros

```bash
sudo apt update
sudo apt install python3 python3-venv fonts-jetbrains-mono
```

clone the repo and basically done, but

do these commands:

```bash
cd ~/WallGen
python3 -m venv .venv
source .venv/bin/activate
pip install Pillow
```

## 2. Put the image

Copy an PNG, JPG or WEBP image to `input/`.

You can put how many you want

## 3. Generating

If everythig was done properly, you can just 

```bash
python main.py
```

The result will be on `output/wallpaper.png`.

## 4. Personalization

Open `main.py` and change the MAIN CONFIGURATIONS section:

- `WIDTH` and `HEIGHT`: resolution variables, put your monitor res, it will fit like a glove. Or use a higher res, idc.
- `COLUMNS`: characters on the horizontal line
- `CONTRAST` and `BRIGHTNESS`: how it will look.
- `PALETTE`: HEX codes, the darkest to the brightest.
- `BACKGROUND`: bg color.
- `CHARACTERS`: characters used to form the ASCII art.

The inicial palette use a yellowish green and ends with `#B7F731`.
