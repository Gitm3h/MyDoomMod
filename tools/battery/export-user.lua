-- Exports each layer of the user's battery.aseprite on its own, plus the full
-- composite, so the role of every layer can be identified.

local SRC = "C:/Users/M3h/Desktop/MyDoomMod/graphics/source/battery.aseprite"
local OUT = "C:/Users/M3h/Desktop/MyDoomMod/tools/battery/user-frames/"

local spr = app.open(SRC)
if not spr then
  print("could not open " .. SRC)
  return
end

app.fs.makeDirectory(OUT)

-- full composite
for _, layer in ipairs(spr.layers) do layer.isVisible = true end
spr:saveCopyAs(OUT .. "composite.png")

-- each layer alone
for i, layer in ipairs(spr.layers) do
  for j, other in ipairs(spr.layers) do
    other.isVisible = (i == j)
  end
  local name = string.format("layer%d.png", i)
  spr:saveCopyAs(OUT .. name)
end

-- cumulative: layers 1..n, which is what a charging bar probably should show
for i, layer in ipairs(spr.layers) do
  for j, other in ipairs(spr.layers) do
    other.isVisible = (j <= i)
  end
  local name = string.format("upto%d.png", i)
  spr:saveCopyAs(OUT .. name)
end

print("exported to " .. OUT)
