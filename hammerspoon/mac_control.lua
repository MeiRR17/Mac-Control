-- Optional, independent menu. No hotkeys or automatic application launches.
local M = {}
local menu
local profiles = {
  Development = {"Visual Studio Code", "Terminal", "ChatGPT"},
  Study = {"Preview", "ChatGPT"},
  Music = {"Wispr Flow", "Google Chrome"},
  Management = {"Google Chrome", "ChatGPT"}
}
function M.start()
  if menu then return end
  menu = hs.menubar.new()
  if not menu then return end
  menu:setTitle("MC")
  local items = {}
  for _, name in ipairs({"Development", "Study", "Music", "Management"}) do
    local apps = profiles[name]
    table.insert(items, {title = name, fn = function()
      for _, app in ipairs(apps) do
        if not hs.application.launchOrFocus(app) then hs.alert.show("Cannot open " .. app) end
      end
    end})
  end
  table.insert(items, {title = "-"})
  table.insert(items, {title = "Stop Mac-Control menu", fn = function() M.stop() end})
  menu:setMenu(items)
end
function M.stop()
  if menu then menu:delete(); menu = nil end
end
return M
