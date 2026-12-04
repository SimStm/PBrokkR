# Procedural heights

With the **Generate (procedural)** kind there is no input image: a generator draws the height from a **seed**. The
result always tiles, looks the same at any resolution, and the same seed always gives the same image.

![The four procedural presets: the height above, the lit result below](/images/cmp_procedural.jpg)

## The generators

| Generator | Looks like | Main controls |
| --- | --- | --- |
| **bubbles** | Packed round bubbles of mixed sizes | smallest and largest radius, coverage, how much they press into each other, the profile of a bubble |
| **ropes** | Long ridges that run in one direction | direction, how much it wanders, distance between ropes, their length, sharpness |
| **billows** | Soft cloudy masses | size of the largest ones, number of scales, softness |
| **layers** | A mix of the others | `proc_layers`, see below |

## The seed

![The same generator with four seeds](/images/cmp_proc_seed.jpg)

Change `proc_seed` to get another arrangement with the same character. In the app, the dice button next to the seed
picks a new one.

## Mixing generators

`proc_layers` combines several generators. Each item is `generator:mode:weight`, separated by commas:

```text
billows:add:1, bubbles:max:0.8, ropes:multiply:0.3
```

| Mode | Effect |
| --- | --- |
| `add` | Sums the layer onto what is below |
| `max` | Keeps the higher of the two: bubbles sitting on billows |
| `multiply` | Darkens by the layer: ropes carved into the surface |

Each layer gets its own seed (`proc_seed` + its position), so they do not line up.

![The procedural card in the app, with the generator, the seed and the layers](/images/app_procedural_card.jpg)

## On the command line

```powershell
.\pbrgen.cmd generate --kind procedural -p proc_bubbles --size 2048 --set proc_seed=7 -o out\bubbles
```

`--size` sets the resolution, since there is no input to take it from.
