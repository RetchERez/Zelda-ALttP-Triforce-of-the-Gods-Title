local OUT = [[work/vmap]]
local f = 0
local function dump(name)
  local t = {}
  for i = 0, 65535 do t[#t+1] = string.char(emu.read(i, emu.memType.snesVideoRam)) end
  local h = io.open(OUT .. "/" .. name .. ".vram", "wb"); h:write(table.concat(t)); h:close()
  local o = {}
  for i = 0, 543 do o[#o+1] = string.char(emu.read(i, emu.memType.snesSpriteRam)) end
  h = io.open(OUT .. "/" .. name .. ".oam", "wb"); h:write(table.concat(o)); h:close()
  local s = emu.getState()
  h = io.open(OUT .. "/" .. name .. ".txt", "w")
  for k, v in pairs(s) do if string.find(k, "^ppu%.") then h:write(k .. "=" .. tostring(v) .. "\n") end end
  h:close()
end
emu.addEventCallback(function()
  f = f + 1
  if f >= 760 and f <= 9600 and f % 40 == 0 then dump(string.format("f%05d", f)) end
  if f >= 9600 then emu.stop(0) end
end, emu.eventType.endFrame)
