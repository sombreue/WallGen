# ASCII Wallpaper Generator

Gerador de wallpaper vertical em arte ASCII, com paleta HEX personalizável.

## 1. Preparação

No Linux Mint, instale as dependências:

```bash
sudo apt update
sudo apt install python3 python3-venv fonts-jetbrains-mono
```

Entre na pasta do projeto e crie o ambiente virtual:

```bash
cd ~/Projetos/ascii-wallpaper
python3 -m venv .venv
source .venv/bin/activate
pip install Pillow
```

## 2. Colocar a imagem

Copie uma imagem PNG, JPG ou WEBP para a pasta `input/`.

Se houver mais de uma imagem, o programa perguntará qual deseja usar.

## 3. Gerar

Com o ambiente virtual ativado:

```bash
python main.py
```

O resultado aparecerá em `output/wallpaper.png`.

## 4. Personalizar

Abra `main.py` e altere a seção CONFIGURAÇÕES PRINCIPAIS:

- `WIDTH` e `HEIGHT`: resolução final.
- `COLUMNS`: quantidade de caracteres na horizontal.
- `CONTRAST` e `BRIGHTNESS`: aparência da conversão.
- `PALETTE`: cores HEX, da mais escura para a mais clara.
- `BACKGROUND`: cor do fundo.
- `CHARACTERS`: conjunto de caracteres ASCII.

A paleta inicial usa tons de verde e termina em `#B7F731`.
