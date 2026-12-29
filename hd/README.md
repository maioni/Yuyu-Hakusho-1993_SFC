# HD mode / Modo HD

[English](#english) · [Português](#português)

## Examples / Exemplos

Click an image to see it full size. / Clique na imagem para ver em tamanho real.

**Fight / Luta**

![Fight / Luta: no filter, 1, 2 and 3](img/fight.png)

**Story mode / Modo História**

![Story mode / Modo História: no filter, 1, 2 and 3](img/story.png)

## English

Three filters that smooth the picture while the game runs. They work with the 1993 and the 1994 game, with or without MSU-1. They do not change the ROM, the patch or your saves, and they can be turned off at any time.

| File in `filtros/` | Result | Graphics card |
|---|---|---|
| `1_HD_suave.slangp` | Smooth, rounded outlines. **Start here.** | any recent one |
| `2_HD_neural.slangp` | The smooth one, sharpened by a small neural network | needs more power |
| `3_HD_nitido.slangp` | Crisp edges | any recent one |

**Before you start:** download the whole `hd` folder (on GitHub: **Code > Download ZIP**) and keep `filtros` complete. The `.slangp` files need the `passos` folder next to them.

### Without scripts

**Windows, Snes9x 1.60 or newer**
1. Open the game.
2. Go to **Video > Display Configuration** (Alt+F5).
3. In **Output Method**, choose **OpenGL**.
4. Tick **Use Shader**.
5. Under **OpenGL/Vulkan Shader File**, click **...** and choose one of the three `.slangp` files.
6. Click **OK**. Snes9x remembers the choice.

To turn it off, untick **Use Shader**.

**Linux, Snes9x (GTK version)**
1. Open **Preferences** and go to the display options.
2. Tick **Shader** and choose one of the three `.slangp` files.

**Windows, Linux or Mac, RetroArch** (on a Mac this is the way to do it: Snes9x for Mac does not accept these filters)
1. **Load Core > Download a Core** and choose **Snes9x**.
2. **Settings > Drivers > Video**: choose `vulkan` or `glcore`, then restart RetroArch.
3. Open the game.
4. Press F1 and go to **Quick Menu > Shaders**. Turn shaders on and load one of the three `.slangp` files as a preset.
5. In the same menu, save it as the **game preset** so it loads by itself next time.

### With the scripts (Linux and Mac)

They open the game in RetroArch with the filter already on. RetroArch and its Snes9x core must be installed.
1. Put the game (`.sfc`) in this folder. With MSU-1, put the `.msu` and `.pcm` files here too.
2. Linux: run `./jogar_linux.sh`. Mac: open `jogar_mac.command`.
3. Type 1, 2 or 3 for the filter, or 0 for none.

If macOS blocks the file: open Terminal, type `bash` and a space, drag the file onto the window and press Enter.

### If something goes wrong

- **Black screen or shader error in Snes9x:** change **Output Method** from OpenGL to **Vulkan**.
- **Slow game:** use filter 1 or 3.
- **The file does not load:** the `passos` folder is missing, or the emulator is using Direct3D.

## Português

Três filtros que suavizam a imagem com o jogo rodando. Servem para o jogo de 1993 e o de 1994, com ou sem MSU-1. Não mudam a ROM, o patch nem os teus saves, e podem ser desligados a qualquer momento.

| Arquivo em `filtros/` | Resultado | Placa de vídeo |
|---|---|---|
| `1_HD_suave.slangp` | Contornos arredondados e suaves. **Comece por este.** | qualquer uma recente |
| `2_HD_neural.slangp` | O suave, afiado por uma pequena rede neural | exige mais |
| `3_HD_nitido.slangp` | Bordas bem definidas | qualquer uma recente |

**Antes de começar:** baixe a pasta `hd` inteira (no GitHub: **Code > Download ZIP**) e mantenha `filtros` completa. Os `.slangp` precisam da pasta `passos` ao lado deles.

### Sem usar scripts

**Windows, Snes9x 1.60 ou mais novo**
1. Abra o jogo.
2. Vá em **Video > Display Configuration** (Alt+F5).
3. Em **Output Method**, escolha **OpenGL**.
4. Marque **Use Shader**.
5. Em **OpenGL/Vulkan Shader File**, clique em **...** e escolha um dos três `.slangp`.
6. Clique em **OK**. O Snes9x guarda a escolha.

Para desligar, desmarque **Use Shader**.

**Linux, Snes9x (versão GTK)**
1. Abra as **Preferências** e vá às opções de vídeo.
2. Marque **Shader** e escolha um dos três `.slangp`.

**Windows, Linux ou Mac, RetroArch** (no Mac é este o caminho: o Snes9x de Mac não aceita estes filtros)
1. **Load Core > Download a Core** e escolha **Snes9x**.
2. **Settings > Drivers > Video**: escolha `vulkan` ou `glcore` e reinicie o RetroArch.
3. Abra o jogo.
4. Aperte F1 e vá em **Quick Menu > Shaders**. Ligue os shaders e carregue um dos três `.slangp` como preset.
5. No mesmo menu, salve como **preset do jogo** (game preset) para ele abrir sozinho da próxima vez.

### Com os scripts (Linux e Mac)

Eles abrem o jogo no RetroArch já com o filtro. O RetroArch e o núcleo Snes9x precisam estar instalados.
1. Ponha o jogo (`.sfc`) nesta pasta. Com MSU-1, ponha também o `.msu` e os `.pcm`.
2. Linux: rode `./jogar_linux.sh`. Mac: abra `jogar_mac.command`.
3. Digite 1, 2 ou 3 para o filtro, ou 0 para nenhum.

Se o Mac bloquear o arquivo: abra o Terminal, digite `bash` e um espaço, arraste o arquivo para a janela e tecle Enter.

### Se algo der errado

- **Tela preta ou erro de shader no Snes9x:** troque o **Output Method** de OpenGL para **Vulkan**.
- **Jogo lento:** use o filtro 1 ou o 3.
- **O arquivo não carrega:** falta a pasta `passos`, ou o emulador está em Direct3D.

## Credits / Créditos

ScaleFX and reverse-AA post-3x (Sp00kyFox), CuNNy (funnyplanter), xBRZ (Zenju, Hyllian), jinc2 (Hyllian), bicubic (Team XBMC, Stefanos A.), from [libretro/slang-shaders](https://github.com/libretro/slang-shaders). Each file keeps its own licence. / Cada arquivo mantém a sua licença.

Filters tested in Snes9x and RetroArch builds on Linux. Not tested on a real Mac. / Filtros testados no Linux. Não testados num Mac de verdade.
