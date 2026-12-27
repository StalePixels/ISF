-- Runs the original in a 48K Spectrum in MAME, from the bytes of the tape, with
-- the controls of a list, and writes its state after each interrupt in which
-- the enemies count. test/rules/rules.py starts it and says what the lines mean.
local out = assert(io.open(os.getenv("ISF_LOG"), "w"))
local m = manager.machine
local cpu = m.devices[":maincpu"]
local mem, ports = cpu.spaces["program"], cpu.spaces["io"]
local rd, wr = function(a) return mem:read_u8(a) end, function(a, v) mem:write_u8(a, v) end
local function word(a) return rd(a) | rd(a + 1) << 8 end
local KEYS = 0x5b60             -- where the patched game reads its controls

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

back = 0
drawn, hits, inside = 0, 0, false
local tick, entered, fresh, started, done, nwin, ndrop, last = 0, false, false, false, false, 0, 0, 0
local digit
local function say(...) if not done then out:write(string.format(...), "\n") end end
local function finish(why)
    if done then return end
    say("%s", why)
    done = true
    out:close()
    m:exit()
end

local font = {}
local function glyph(a)
    local t = {}
    for i = 0, 7 do t[#t + 1] = string.char(rd(a + i)) end
    return table.concat(t)
end
local function cell(row, column)
    local a = 0x4000 | (row & 24) << 8 | (row & 7) << 5 | column
    local t = {}
    for i = 0, 7 do t[#t + 1] = string.char(rd(a + i * 256)) end
    return font[table.concat(t)] or "?"
end
local function text(first, last)
    for row = first, last or 23 do
        local t = {}
        for c = 0, 31 do t[#t + 1] = cell(row, c) end
        local s = table.concat(t):gsub("%s+$", "")
        if s ~= "" then say("X %d %s", row, s) end
    end
end
local function room_sum()
    local h = 0
    for y = 64, 191 do
        local a = 0x4000 | (y & 192) << 5 | (y & 7) << 8 | (y & 56) << 2
        for c = 0, 31 do h = (h * 31 + rd(a + c)) & 0xffffffff end
    end
    return h
end

local function state()
    local h = 0
    for a = 0xd74f, 0xd74f + 719 do h = (h * 31 + rd(a)) & 0xffffffff end
    local p = {}
    for a = 0xcc43, 0xcc47 do p[#p + 1] = rd(a) end
    return string.format("%d,%d f%d room %d energy %d lives %d e %d,%d f%d %d,%d f%d pockets %s places %08x",
        rd(0xbcf7), rd(0xbcf8), rd(0xbcf9), rd(0xc1cc), rd(0xec27), rd(0xec28), rd(0xbcff), rd(0xbd00), rd(0xbd01),
        rd(0xbd07), rd(0xbd08), rd(0xbd09), table.concat(p, ","), h)
end

local SET = { x = 0xbcf7, y = 0xbcf8, energy = 0xec27, lives = 0xec28 }
local function set(w)
    local i = 2
    while w[i] do
        if w[i] == "pockets" then
            for n = 0, 4 do wr(0xcc43 + n, tonumber(w[i + 1 + n])) end
            i = i + 6
        else
            local v = tonumber(w[i + 1])
            if w[i] == "room" then
                wr(0xc1cc, v)
                cpu.state["IX"].value = 0xd199 + 4 * v
            else
                wr(SET[w[i]], v)
            end
            i = i + 2
        end
    end
end

-- what the game gets when it reads its controls, by the place that asks
local function controls()
    local caller = word(cpu.state["SP"].value)
    if caller == 0xc733 then
        asked = true
        if fresh then
            fresh = false
            say("R %d %08x", tick, room_sum())
            if os.getenv("ISF_PIXELS") then
                for y = 64, 191 do
                    local a, t = 0x4000 | (y & 192) << 5 | (y & 7) << 8 | (y & 56) << 2, {}
                    for c = 0, 31 do t[#t + 1] = string.format("%02x", rd(a + c)) end
                    say("P %d %s", y, table.concat(t))
                end
            end
        end
        if sets[1] and sets[1].at <= tick then
            set(table.remove(sets, 1).w)
            back = 51
            return 16
        end
        if not keys[tick + 1] then finish("DONE") return 0 end
        return keys[tick + 1]
    elseif caller == 0xcd16 then
        if back > 0 then
            back = back - 1
            return back > 0 and 8 or 16
        end
        nwin = nwin + 1
        if not window[nwin] then finish("NO WINDOW") return 0 end
        return window[nwin]
    elseif caller == 0xcf40 then
        return digit and 0 or 16
    elseif caller == 0xd07f then
        say("FIRE")
        text(8)
        return 16
    end
    return 0
end

local SOUNDS = { [0xc5cd] = 1, [0xc5dd] = 2, [0xc5ed] = 3, [0xc618] = 4, [0xc62f] = 5, [0xc646] = 6, [0xc6c9] = 7 }
local function start()
    local f = assert(io.open(os.getenv("ISF_TAP"), "rb"))
    f:seek("set", 5987)
    local code = f:read(40535)
    f:close()
    for i = 1, #code do wr(0x61a8 + i - 1, code:byte(i)) end
    for c = 32, 124 do font[glyph(0x7530 + c * 8)] = string.char(c) end
    -- the keyboard controls: LD A,(KEYS); LD (0xC1CE),A; RET
    for i, v in ipairs { 0x3a, KEYS & 255, KEYS >> 8, 0x32, 0xce, 0xc1, 0xc9 } do wr(0xc4de + i - 1, v) end
    tap_keys = mem:install_read_tap(KEYS, KEYS, "controls", controls)
    tap_run = mem:install_write_tap(0xc1ec, 0xc1ec, "running", function(_, v) if v == 0 then entered = false end end)
    tap_count = mem:install_write_tap(0xc1d9, 0xc1d9, "count", function()
        local pc = cpu.state["PC"].value
        if pc >= 0xe9db and pc <= 0xe9e0 then
            entered, fresh = true, true
        elseif entered then
            tick = tick + 1
            -- the main program was busy with a move, and not in a HALT that
            -- asks for nothing
            if nested then
                say("L %d 2 %d", tick, hits)
            elseif moved == 0 and busy and not (from == 0xc908 or from == 0xcc7c) then
                say("L %d %d %d", tick, asked and 1 or 0, drawn)
            end
            busy, asked, drawn, hits = moved ~= 0, false, 0, 0
            say("F %d %d", tick, began)
        end
    end)
    -- the interrupt keeps the picture of the player here, first of all
    tap_begin = mem:install_write_tap(0xc29b, 0xc29b, "begin", function()
        nested = inside
        began, moved, inside = m.time:as_ticks(3500000) // 69888, rd(0xc1f2), true
        from = word(cpu.state["SP"].value + 18)       -- what it interrupted
    end)
    tap_draw = mem:install_write_tap(0xbd38, 0xbd38, "draw", function() busy = true end)
    tap_drawn = mem:install_write_tap(0xbcf9, 0xbcf9, "drawn", function() if not inside then drawn = drawn + 1 end end)
    tap_energy = mem:install_write_tap(0xec27, 0xec27, "energy", function() hits = hits + 1 end)
    tap_sound = mem:install_read_tap(0xc666, 0xc666, "sound", function()
        local s = SOUNDS[word(cpu.state["SP"].value) - 3]
        if s == 7 then return end
        say("S%d", s or -1)
    end)
    tap_port = ports:install_read_tap(0x00fe, 0xfffe, "ports", function(a, v)
        if a & 0xff ~= 0xfe then return end
        local row, pc = a >> 8, cpu.state["PC"].value
        if row == 0xfe and pc >= 0xc27b and pc <= 0xc27e then
            inside = false
            if entered then
                say("T %d %s", tick, state())
                last = tick
            end
            return v | 0x1f
        elseif row == 0xf7 and pc >= 0xcf25 and pc <= 0xcf2a then
            ndrop = ndrop + 1
            if not drop[ndrop] then finish("NO DROP") return v end
            digit = tonumber(drop[ndrop])
            say("DROP")
            text(8)
            return digit and (v | 0x1f) & ~(1 << (digit - 1)) or v | 0x1f
        elseif row == 0xfd and pc >= 0xc51d and pc <= 0xc523 then
            if last > 0 then finish("MENU") return v end
            return (v | 0x1f) & 0xfd
        elseif row == 0 then
            say("ANY")
            text(0, 7)
            return v & 0xfe
        end
        return v | 0x1f
    end)
    cpu.state["IY"].value = 0x5c3a
    cpu.state["SP"].value = 0x61a0
    cpu.state["PC"].value = 0xc1c5
    started = true
end

local frames, seen, seen_at = 0, -1, 0
notifier = emu.add_machine_frame_notifier(function()
    frames = frames + 1
    if frames == 100 then
        local ok, e = pcall(start)
        if not ok then finish("ERR " .. tostring(e)) end
    end
    if tick ~= seen then seen, seen_at = tick, frames end
    if started and frames - seen_at > 2000 then finish("STOPPED") end
end)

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
