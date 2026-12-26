-- Reads the user's battery.aseprite and reports its structure, then exports one
-- PNG per frame so the design can be looked at.

local SRC = "C:/Users/M3h/Desktop/MyDoomMod/graphics/source/battery.aseprite"
local OUT = "C:/Users/M3h/Desktop/MyDoomMod/tools/battery/user-frames/"

local spr = app.open(SRC)
if not spr then
  print("could not open " .. SRC)
  return
end

print(string.format("SIZE %dx%d  FRAMES %d  LAYERS %d  COLORMODE %s",
  spr.width, spr.height, #spr.frames, #spr.layers, tostring(spr.colorMode)))

print("-- layers, bottom to top --")
for i, layer in ipairs(spr.layers) do
  print(string.format("  [%d] name=%q visible=%s opacity=%d blend=%s group=%s",
    i, layer.name, tostring(layer.isVisible), layer.opacity,
    tostring(layer.blendMode), tostring(layer.isGroup)))
end

print("-- frames --")
for i, frame in ipairs(spr.frames) do
  print(string.format("  frame %d  duration %dms", i, frame.duration))
end

print("-- cels (layer / frame / bounds) --")
for i, layer in ipairs(spr.layers) do
  for j, cel in ipairs(layer.cels) do
    local b = cel.bounds
    print(string.format("  layer=%q frame=%d  %dx%d at (%d,%d)",
      layer.name, cel.frame.frameNumber, b.width, b.height, b.x, b.y))
  end
end

print("-- tags --")
for i, tag in ipairs(spr.tags) do
  print(string.format("  tag %q frames %d..%d", tag.name,
    tag.fromFrame.frameNumber, tag.toFrame.frameNumber))
end

print("-- colours per layer (most common) --")
for i, layer in ipairs(spr.layers) do
  local counts = {}
  for j, cel in ipairs(layer.cels) do
    local img = cel.image
    local b = cel.bounds
    for y = 0, b.height - 1 do
      for x = 0, b.width - 1 do
        local p = img:getPixel(x, y)
        if app.pixelColor.rgbaA(p) > 0 then
          local key = string.format("%d,%d,%d", app.pixelColor.rgbaR(p),
            app.pixelColor.rgbaG(p), app.pixelColor.rgbaB(p))
          counts[key] = (counts[key] or 0) + 1
        end
      end
    end
  end
  local list = {}
  for k, v in pairs(counts) do table.insert(list, { k = k, v = v }) end
  table.sort(list, function(a, b) return a.v > b.v end)
  local parts = {}
  for n = 1, math.min(#list, 6) do
    table.insert(parts, list[n].k .. " x" .. list[n].v)
  end
  print(string.format("  %q: %s", layer.name, table.concat(parts, " | ")))
end

app.fs.makeDirectory(OUT)
for i = 1, #spr.frames do
  spr.currentFrame = spr.frames[i]
  spr:saveCopyAs(OUT .. string.format("frame%d.png", i))
end
spr:saveCopyAs(OUT .. "flat.png")
print("exported frames to " .. OUT)
