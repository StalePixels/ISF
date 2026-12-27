-- Runs in the Next, as a probe of pinesy-harness. It gives the game the
-- controls of a list through the keyboard ports, and writes the state after
-- each tick as test/rules/ does. test/next/next.py starts it.
local pinesy = ...
local m = manager.machine
local cpu = m.devices[":maincpu"]
local mem, ports = cpu.spaces["program"], cpu.spaces["io"]
local out = assert(io.open(os.getenv("ISF_LOG"), "w"))
local at = {}
for l in io.lines(os.getenv("ISF_MAP")) do
    local n, a = l:match("^_(%w[%w_]*)%s+= %$(%x+)")
    if n then at[n] = tonumber(a, 16) end
end
local function get(n, o) return mem:read_u8(at[n] + (o or 0)) end
local function put(n, o, v) mem:write_u8(at[n] + o, v) end
local function word(n) return get(n) | get(n, 1) << 8 end
-- a byte of the original in RAM, by its address there
local function org(a) return pinesy.ram_read(0x40000 + 48 * 0x2000 + a - 0x61a8, 1):byte() end

local BITS = { L = 1, R = 2, U = 4, D = 8, F = 16, ["-"] = 0 }
local keys, window, drop, sets = {}, {}, {}, {}
for l in io.lines(os.getenv("ISF_LIST")) do
    local w = {}
    for x in l:gmatch("%S+") do w[#w + 1] = x end
    if w[1] == "keys" then
        local v = 0
        for c in w[2]:gmatch(".") do v = v | BITS[c] end
        for _ = 1, tonumber(w[3] or 1) do keys[#keys + 1] = v end
    elseif w[1] == "window" then
        for i = 2, #w do
            for _ = 1, tonumber(w[i]:sub(2)) or 1 do window[#window + 1] = BITS[w[i]:sub(1, 1)] end
        end
    elseif w[1] == "drop" then
        drop[#drop + 1] = w[2]
    elseif w[1] == "set" then
        sets[#sets + 1] = { at = #keys, w = w }
    end
end

local done, back, nwin, ndrop, last, frames, value, digit, chosen = false, 0, 0, 0, 0, 0, 0, nil, false
reading = 0
local function say(...) if not done then out:write(string.format(...), "\n") end end
local function finish(why)
    if done then return end
    say("%s", why)
    done = true
    out:close()
    m:exit()
end

local function state()
    local places = pinesy.ram_read(0x40000 + 48 * 0x2000 + 0xd74f - 0x61a8, 720)
    local h, p = 0, {}
    for i = 1, 720 do h = (h * 31 + places:byte(i)) & 0xffffffff end
    for i = 0, 4 do p[#p + 1] = get("pockets", i) end
    local function thing(n) return get("things", 5 * n), get("things", 5 * n + 1), get("things", 5 * n + 4) end
    local x, y, f = thing(0)
    local x1, y1, f1 = thing(1)
    local x2, y2, f2 = thing(2)
    return string.format("%d,%d f%d room %d energy %d lives %d e %d,%d f%d %d,%d f%d pockets %s places %08x",
        x, y, f, get("room"), get("energy"), get("lives"), x1, y1, f1, x2, y2, f2, table.concat(p, ","), h)
end

local function set(w)
    local i = 2
    while w[i] do
        if w[i] == "pockets" then
            for n = 0, 4 do put("pockets", n, tonumber(w[i + 1 + n])) end
            i = i + 6
        else
            local v = tonumber(w[i + 1])
            if w[i] == "x" then put("things", 0, v)
            elseif w[i] == "y" then put("things", 1, v)
            else put(w[i], 0, v) end
            if w[i] == "room" then
                for n = 0, 3 do put("exits", n, org(0xd199 + 4 * v + n)) end
            end
            i = i + 2
        end
    end
end

-- the six sprites of the three things, with the pixels of each
if os.getenv("ISF_SPRITES") then
    local log = assert(io.open(os.getenv("ISF_SPRITES"), "w"))
    local attributes, patterns = m.memory.shares[":sprites:attr_ram"], m.memory.shares[":sprites:pattern_ram"]
    function sprites()
        for n = 0, 5 do
            local t, p = {}, {}
            for i = 0, 4 do t[#t + 1] = string.format("%02x", attributes:read_u8(8 * n + i)) end
            local pattern = attributes:read_u8(8 * n + 3) & 63
            for i = 0, 255 do p[#p + 1] = string.format("%02x", patterns:read_u8(256 * pattern + i)) end
            local o = 5 * (n // 2)
            log:write(string.format("%d %d %d %d %d %s %s\n", get("room"), n, get("things", o), get("things", o + 1),
                get("things", o + 4), table.concat(t), table.concat(p)))
        end
    end
end

-- the game writes here what it wants before it reads the ports
asked_tap = mem:install_write_tap(at.asked, at.asked, "asked", function(_, ask)
    if not here then return end
    local tick = word("play_ticks")
    value = 0
    reading = 5                 -- one for each key
    if ask == 0 then
        if sets[1] and sets[1].at <= tick then
            set(table.remove(sets, 1).w)
            moved = true                -- the sprites know it after the options
            back, value = 51, 16
        elseif not keys[tick + 1] then
            finish("DONE")
        else
            value = keys[tick + 1]
        end
    elseif ask == 1 then
        moved = false
        if back > 0 then
            back = back - 1
            value = back > 0 and 8 or 16
        else
            nwin = nwin + 1
            if not window[nwin] then finish("NO WINDOW") end
            value = window[nwin] or 0
        end
    elseif ask == 2 then
        if chosen then
            chosen, value = false, digit and 0 or 16
        else
            ndrop = ndrop + 1
            if not drop[ndrop] then finish("NO DROP") end
            digit = tonumber(drop[ndrop] or "f")
            chosen = not digit
            reading = 0
            say("DROP")
        end
    elseif ask == 3 then
        say("FIRE")
        value = 16
    end
end)

-- the keys of the start: N M A Z and SPACE
local ROWS = { [7] = { { 1, 8 }, { 2, 4 }, { 16, 1 } }, [1] = { { 4, 1 } }, [0] = { { 8, 2 } } }
port_tap = ports:install_read_tap(0x00fe, 0xfffe, "ports", function(a, v)
    if a & 0xff ~= 0xfe then return end
    -- the program is there when its request for the loading screen is
    if not here then
        if mem:read_u32(at.loading_request) ~= 0x0002f700 or get("lives") > 4 then return end
        here = true
    end
    local high, row = a >> 8 ~ 0xff, 0
    if high == 0xff then return v & 0xfe end        -- any key
    while high > 1 do high, row = high >> 1, row + 1 end
    local down = 0
    for _, k in ipairs(ROWS[row] or {}) do if value & k[1] ~= 0 then down = down | k[2] end end
    if reading > 0 then
        reading = reading - 1
    elseif row == 0 and get("running") ~= 0 then
        -- the last thing in a tick
        say("T %d %s", word("play_ticks"), state())
        say("F %d %d", word("play_ticks"), frames)
        last = word("play_ticks")
        if sprites and last % 3 == 0 and not moved then sprites() end
    elseif row == 1 and get("room") == 0 or row == 1 and word("play_ticks") == 0 and last == 0 and get("running") == 0 then
        down = 2                                    -- S starts a game
    elseif row == 1 and last > 0 and word("play_ticks") == 0 then
        finish("MENU")
    elseif row == 3 and get("asked") == 2 and digit then
        down = 1 << (digit - 1)
    end
    return (v | 0x1f) & ~down
end)
frame_tap = emu.add_machine_frame_notifier(function() frames = frames + 1 end)

-- each change of the speaker, in T-states of 3.5 MHz
if os.getenv("ISF_SOUND") then
    local log, level = assert(io.open(os.getenv("ISF_SOUND"), "w")), 0
    speaker_tap = ports:install_write_tap(0x00fe, 0xfffe, "speaker", function(a, v)
        if a & 1 == 0 and v & 16 ~= level then
            level = v & 16
            log:write(m.time:as_ticks(3500000), "\n")
        end
    end)
end
