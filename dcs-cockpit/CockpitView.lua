-- CockpitView: sends cockpit argument values to server.py (read-only)
package.path  = package.path  .. ";.\\LuaSocket\\?.lua"
package.cpath = package.cpath .. ";.\\LuaSocket\\?.dll"
local socket = require("socket")

local logfile = lfs.writedir() .. [[Logs\CockpitView.log]]
do local f = io.open(logfile, "w") if f then f:close() end end
local said = {}
local function write(msg)
  local f = io.open(logfile, "a")
  if f then f:write(os.date("%H:%M:%S "), msg, "\n") f:close() end
end
local function say(msg)  -- each message once
  if not said[msg] then said[msg] = true; write(msg) end
end
say("loaded")
local udp = socket.udp()
udp:setpeername("127.0.0.1", 7790)

local rx = socket.udp()
rx:setsockname("127.0.0.1", 7791)
rx:settimeout(0)
local held = {}  -- buttons waiting to be released

local function presses(t)
  for i = #held, 1, -1 do
    local h = held[i]
    if t >= h.at then
      GetDevice(h.dev):performClickableAction(h.cmd, 0)
      table.remove(held, i)
    end
  end
  for _ = 1, 10 do
    local msg = rx:receive()
    if not msg then break end
    local d, c, want = msg:match("^(%d+),(%d+),(.+)$")
    local me = LoGetSelfData()
    if d and me and me.Name:sub(1, #want) == want then
      d, c = tonumber(d), tonumber(c)
      GetDevice(d):performClickableAction(c, 1)
      held[#held+1] = { dev = d, cmd = c, at = t + 0.1 }
    end
  end
end

local prev = LuaExportAfterNextFrame
local nextSend, nextBeat, count = 0, 0, 0

function LuaExportAfterNextFrame()
  if prev then
    local ok, err = pcall(prev)
    if not ok then say("another export script failed: " .. tostring(err)) end
  end
  local t = LoGetModelTime()
  local ok, err = pcall(presses, t)
  if not ok then say("press error: " .. tostring(err)) end
  if t >= nextBeat then
    nextBeat = t + 5
    write("running, packets sent: " .. count)
  end
  if t >= nextSend then
    nextSend = t + 0.1
    local ok2, err2 = pcall(function()
      local me, dev = LoGetSelfData(), GetDevice(0)
      if not me then return say("no own aircraft: not in a cockpit, or export blocked") end
      if not dev or type(dev) == "number" then return say("cockpit device 0 unavailable") end
      dev:update_arguments()
      local out = { "name=" .. me.Name }
      local yaw, asl, agl = LoGetMagneticYaw(), LoGetAltitudeAboveSeaLevel(), LoGetAltitudeAboveGroundLevel()
      if yaw then out[#out+1] = string.format("hdg=%.1f", math.deg(yaw) % 360) end
      if asl then out[#out+1] = string.format("asl=%.0f", asl * 3.28084) end
      if agl then out[#out+1] = string.format("agl=%.0f", agl * 3.28084) end
      for i = 1, 1000 do
        local v = dev:get_argument_value(i)
        if math.abs(v) > 0.005 then out[#out+1] = string.format("%d=%.2f", i, v) end
      end
      local sent, why = udp:send(table.concat(out, ";"))
      if sent then count = count + 1 end
      say(sent and ("sending " .. me.Name) or ("send failed: " .. tostring(why)))
    end)
    if not ok2 then say("read error: " .. tostring(err2)) end
  end
end
