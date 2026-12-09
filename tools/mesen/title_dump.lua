local OUT = [[work]]
local f = 0
local SHOTS = {[900]=1,[1000]=1,[1100]=1}
local function dumpmem(name, mt, size)
  local h = io.open(OUT .. "/" .. name, "wb")
  local t = {}
  for i = 0, size-1 do t[#t+1] = string.char(emu.read(i, mt)) end
  h:write(table.concat(t)); h:close()
end
emu.addEventCallback(function()
  f = f + 1
  if SHOTS[f] then
    local h = io.open(OUT .. "/f" .. f .. ".png", "wb"); h:write(emu.takeScreenshot()); h:close()
  end
  if f == 1000 then
    dumpmem("vram.bin", emu.memType.snesVideoRam, 65536)
    dumpmem("cgram.bin", emu.memType.snesCgRam, 512)
    dumpmem("oam.bin", emu.memType.snesSpriteRam, 544)
    local s = emu.getState()
    local h = io.open(OUT .. "/state.txt", "w")
    local keys = {}
    for k, v in pairs(s) do if string.find(k, "ppu") then keys[#keys+1] = k end end
    table.sort(keys)
    for _, k in ipairs(keys) do h:write(k .. "=" .. tostring(s[k]) .. "\n") end
    h:close()
  end
  if f >= 1110 then emu.stop(0) end
end, emu.eventType.endFrame)
