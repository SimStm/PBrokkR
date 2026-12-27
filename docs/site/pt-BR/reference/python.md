# API Python

O pipeline é um pacote Python comum, o `pbrgen`. O app, a linha de comando e o servidor MCP são camadas finas sobre as três funções abaixo.

## TL;DR

1. Carregue uma imagem com `io.load_image` e os parâmetros com `Params.from_dict` ou `load_json`.
2. Chame `pipeline.run_array` para ter os mapas na memória.
3. Chame `pipeline.write_outputs` para ter os mesmos arquivos que o app grava.
4. Passe um dicionário `cache` quando rodar a mesma imagem muitas vezes.

## Na memória

```python
from pbrgen import io, pipeline
from pbrgen.params import Params

image = io.load_image("rock.jpg")              # array float32 em [0, 1]
params = Params.from_dict({"input_kind": "photo", "normal_strength": 8.0, "resize": 1024})

maps = pipeline.run_array(params, image)       # {"height": ..., "normal": ..., "ao": ..., ...}
io.save_png("height.png", maps["height"], bits=16)
```

`run_array` devolve um dicionário de arrays float32 na faixa de 0 a 1: os mapas cinza são `(H, W)`, a normal e o albedo `(H, W, 3)`, a textura empacotada `(H, W, 4)`.

## De um arquivo para arquivos

```python
from pbrgen import pipeline
from pbrgen.params import load_json

params = load_json("presets/photo_rock.json")
maps = pipeline.run(params, "rock.jpg")
written = pipeline.write_outputs(maps, "out/rock", params)
```

`write_outputs` grava os mapas, o manifest e o `_params.json`, seguindo o perfil de exportação que está em `params`. É a função por trás de toda exportação, então os arquivos dela são os mesmos do app e da linha de comando.

## Uma altura procedural

```python
params = load_json("presets/proc_bubbles.json")
params.resize = 1024
maps = pipeline.run_array(params, None)        # sem imagem de entrada
```

## Presets, macros e sobrescritas juntos

```python
from pbrgen import cli

params = cli.build_params("photo_rock", {"resize": 2048}, macros={"relief_depth": 1.5, "seamless": True})
```

Isto resolve os parâmetros exatamente como `pbrgen generate -p photo_rock --set resize=2048 --macro relief_depth=1.5`.

## Metadados dos parâmetros

```python
from pbrgen.params import describe

info = describe()["normal_strength"]
print(info["default"], info["range"], info["help_en"], info["affects"])
```

## Reaproveitando trabalho entre execuções

Passe o mesmo dicionário como `cache` enquanto a imagem continuar a mesma, e as primeiras etapas, que são lentas (resize, emenda, foto para altura), são reaproveitadas quando só os parâmetros posteriores mudam. O resultado é idêntico com ou sem o cache.

```python
cache = {}
for strength in (4, 8, 12):
    params.normal_strength = strength
    maps = pipeline.run_array(params, image, cache=cache)
```

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| `No module named pbrgen` | O Python não vê a pasta do código-fonte | Rode a partir dessa pasta, ou aponte o `PYTHONPATH` para ela |
| A altura sai em degraus | Ela foi salva em 8 bits | Use `io.save_png(..., bits=16)` |

## Relacionados

- [Parâmetros](params.md)
- [Linha de comando](cli.md)
- [A partir do código-fonte](../guide/source.md)
