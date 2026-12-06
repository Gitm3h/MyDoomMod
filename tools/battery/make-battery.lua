-- Battery charge bar for the plasma pistol.
--
-- Draws a 5-frame sprite (charge 0..4) and exports one PNG per frame into
-- mod/sprites/ as BATTA0.png .. BATTE0.png (sprite "BATT", frames A-E).
--
-- Re-run after editing colours:
--   Aseprite.exe -b --script tools/battery/make-battery.lua
--
-- The .aseprite in tools/battery/ keeps both layers (shell + fill) so the art
-- can be tweaked by hand afterwards.

local W, H = 40, 12
local ROOT = "C:/Users/M3h/Desktop/MyDoomMod"
local ASE = ROOT .. "/tools/battery/battery.aseprite"
local SPRITES = ROOT .. "/mod/sprites/"

-- palette
local OUTLINE   = Color{ r = 0,   g = 0,   b = 0,   a = 255 }
local BODY      = Color{ r = 74,  g = 74,  b = 82,  a = 255 }
local BODY_TOP  = Color{ r = 106, g = 106, b = 116, a = 255 }
local CAVITY    = Color{ r = 21,  g = 21,  b = 26,  a = 255 }
local NUB       = Color{ r = 58,  g = 58,  b = 66,  a = 255 }

-- fill colours, one per segment, running from plasma blue to explosive orange
local SEGMENT = {
  Color{ r = 43,  g = 95,  b = 134, a = 255 },
  Color{ r = 47,  g = 147, b = 184, a = 255 },
  Color{ r = 217, g = 154, b = 43,  a = 255 },
  Color{ r = 255, g = 106, b = 31,  a = 255 },
}
local GLOW      = Color{ r = 255, g = 217, b = 160, a = 255 }
local HOT_LINE  = Color{ r = 255, g = 154, b = 64,  a = 255 }

local SLOT_X = { 3, 11, 19, 27 }
local SLOT_Y = 4
local SLOT_W = 7
local SLOT_H = 5

local function rect(img, x, y, w, h, col)
  for yy = y, y + h - 1 do
    for xx = x, x + w - 1 do
      img:putPixel(xx, yy, col)
    end
  end
end

local function drawShell(img)
  -- battery body with a 1px outline, rounded by clipping the corners
  rect(img, 0, 1, 37, 10, OUTLINE)
  rect(img, 1, 2, 35, 8, BODY)
  rect(img, 1, 2, 35, 1, BODY_TOP)
  -- nub on the right
  rect(img, 36, 4, 4, 4, OUTLINE)
  rect(img, 37, 5, 2, 2, NUB)
  -- inner cavity
  rect(img, 2, 3, 34, 6, CAVITY)
end

local function drawFill(img, level)
  for i = 1, 4 do
    if i <= level then
      local x = SLOT_X[i]
      rect(img, x, SLOT_Y, SLOT_W, SLOT_H, SEGMENT[i])
      if level >= 4 then
        -- charged: hot highlight along the top of every lit cell
        rect(img, x, SLOT_Y, SLOT_W, 1, GLOW)
        rect(img, x, SLOT_Y + SLOT_H - 1, SLOT_W, 1, GLOW)
      end
    end
  end
end

local spr = Sprite(W, H, ColorMode.RGB)
spr:newEmptyFrame(1) -- ensure the first frame exists

local shell = spr:newLayer()
shell.name = "shell"
local fill = spr:newLayer()
fill.name = "fill"

for level = 0, 4 do
  local frameIndex
  if level == 0 then
    frameIndex = 1
  else
    spr:newEmptyFrame(#spr.frames + 1)
    frameIndex = #spr.frames
  end

  local shellImg = Image(W, H)
  drawShell(shellImg)
  spr:newCel(shell, frameIndex, shellImg, Point(0, 0))

  local fillImg = Image(W, H)
  drawFill(fillImg, level)
  spr:newCel(fill, frameIndex, fillImg, Point(0, 0))

  if level >= 4 then
    -- charged frame: the shell edge picks up the glow
    for x = 0, 36 do
      shellImg:putPixel(x, 1, HOT_LINE)
      shellImg:putPixel(x, 10, HOT_LINE)
    end
  end
end

spr:saveAs(ASE)

-- export one PNG per frame, named so UZDoom reads them as sprite BATT frames A-E
local letters = { "A", "B", "C", "D", "E" }
for level = 0, 4 do
  local out = Sprite(W, H, ColorMode.RGB)
  local img = out.cels[1].image
  drawShell(img)
  drawFill(img, level)
  if level >= 4 then
    for x = 0, 36 do
      img:putPixel(x, 1, HOT_LINE)
      img:putPixel(x, 10, HOT_LINE)
    end
  end
  out:saveCopyAs(SPRITES .. "BATT" .. letters[level + 1] .. "0.png")
end

print("battery: wrote " .. ASE .. " and 5 PNGs")
