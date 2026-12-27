-- Presses real keys and the joystick, as a probe of pinesy-harness, and checks
-- what the game makes of them: the choice of the controls, the keys that a player
-- defines, each kind of control, and the way back to the menu. ISF_HZ=60 runs
-- it at 60 Hz. test/next/keys.py starts it.
local m = manager.machine
local cpu = m.devices[":maincpu"]
local mem, io_space = cpu.spaces["program"], cpu.spaces["io"]
local out = assert(io.open(os.getenv("ISF_LOG"), "w"))
local at = {}
for l in io.lines(os.getenv("ISF_MAP")) do
    local n, a = l:match("^_(%w[%w_]*)%s+= %$(%x+)")
    if n then at[n] = tonumber(a, 16) end
end
local function get(n, o) return mem:read_u8(at[n] + (o or 0)) end
local function ticks() return get("play_ticks") | get("play_ticks", 1) << 8 end

-- the 40 keys by half row and bit, and the left joystick by name
local ROWS = { [0] = "^ZXCV", "ASDFG", "QWERT", "12345", "09876", "POIUY", "\nLKJH", " $MNB" }
local fields = {}
for row, names in pairs(ROWS) do
    for bit = 1, 5 do
        for _, f in pairs(m.ioport.ports[":LINE" .. row].fields) do
            if f.mask == 1 << (bit - 1) then fields[names:sub(bit, bit)] = f end
        end
    end
end
for _, port in pairs(m.ioport.ports) do
    for name, f in pairs(port.fields) do
        if name:find("^Joystick %(L%)") then fields[name] = f end
    end
end
local function field(k) return fields[k] or error("no key " .. k) end

local function wait(n) for _ = 1, n do coroutine.yield() end end
local function press(k, n)
    for x in k:gmatch("[^+]+") do field(x):set_value(1) end
    wait(n or 6)
    for x in k:gmatch("[^+]+") do field(x):clear_value() end
    wait(4)
end
local bad = 0
local function check(name, good, found)
    if not good then bad = bad + 1 end
    out:write(good and "ok    " or "WRONG ", name, found and " (" .. tostring(found) .. ")" or "", "\n")
end
local function start()
    press("S", 6)
    local n = 0
    while ticks() < 20 and n < 400 do wait(1) n = n + 1 end
    check("a game starts", ticks() >= 20 and get("room") == 1, ticks())
end
-- right, left, up, fire, and down in the options
local function play(name, right, left, up, down, fire)
    local x, y = get("things"), get("things", 1)
    press(right, 40)
    check(name .. ": right", get("things") > x + 15, x .. " to " .. get("things"))
    x = get("things")
    press(left, 20)
    check(name .. ": left", get("things") < x - 8, x .. " to " .. get("things"))
    wait(20)
    local top = 255
    field(up):set_value(1)
    for _ = 1, 20 do wait(1) top = math.min(top, get("things", 1)) end
    field(up):clear_value()
    check(name .. ": up", top < 135, top)
    wait(60)
    if not fire then return end
    press(fire, 8)
    wait(40)
    check(name .. ": fire opens the options", get("running") == 0 and get("asked") == 1, get("asked"))
    press(down, 70)
    press(up, 6)
    press(down, 20)
    press(fire, 4)
    wait(70)
    check(name .. ": down to the last line and back", get("running") == 1, get("running"))
end
local function leave()
    press("^+ ", 6)
    wait(20)
    check("CAPS SHIFT and SPACE go to the menu", ticks() == 0 and get("running") == 0, ticks())
end

local function all()
    while m.time:as_double() < 18 do wait(1) end
    if os.getenv("ISF_HZ") == "60" then
        io_space:write_u8(0x243b, 5)
        io_space:write_u8(0x253b, io_space:read_u8(0x253b) | 4)
        wait(20)
    end
    press("X", 6)
    wait(60)
    for _, k in ipairs { { "3", 2 }, { "4", 3 }, { "5", 5 }, { "6", 4 }, { "2", 1 } } do
        press(k[1], 6)
        check("menu " .. k[1], get("control") == k[2], get("control"))
    end
    press("1", 6)
    wait(60)
    for _, k in ipairs { "Q", "Q", "W", "O", "K", "L" } do press(k, 3) wait(50) end
    local code = {}
    for i = 0, 4 do code[#code + 1] = string.format("%02x", get("keys", i)) end
    -- right W, left Q, up O, fire L, down K; the second Q is refused
    check("the keys that a player defines", table.concat(code, " ") == "1d 25 1a 19 11", table.concat(code, " "))
    start()
    local from, t = ticks(), m.time:as_double()
    wait(150)
    local rate = (ticks() - from) / (m.time:as_double() - t)
    -- each frame at 50 Hz, and five of six at 60 Hz
    local hz = m.screens[":screen"].refresh
    check("a tick for each fiftieth of a second", math.abs(rate - (hz > 55 and hz * 5 / 6 or hz)) < 0.5,
        string.format("%.2f a second at %.2f Hz", rate, hz))
    play("keys", "W", "Q", "O", "K", "L")
    leave()
    press("4", 6)
    start()
    play("Sinclair", "7", "6", "9", "8", "0")
    leave()
    press("5", 6)
    start()
    play("cursor", "8", "5", "7", "6", "0")
    leave()
    press("3", 6)
    start()
    play("Kempston", "Joystick (L) Right", "Joystick (L) Left", "Joystick (L) Up", "Joystick (L) Down", "Joystick (L) B")
    leave()
    out:write(bad == 0 and "ALL OK\n" or bad .. " WRONG\n")
end
local run = coroutine.create(function()
    local ok, e = pcall(all)
    if not ok then out:write("ERROR ", e, "\n") end
    out:close()
    m:exit()
end)
frame_tap = emu.add_machine_frame_notifier(function() coroutine.resume(run) end)
