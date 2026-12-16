# Optional Hammerspoon integration
Review the Lua module. Copy mac_control.lua to ~/.hammerspoon/mac_control.lua only if no file exists there. Back up init.lua locally. Append:
```lua
macControl = require("mac_control")
macControl.start()
```
Reload Hammerspoon. MC appears in menu bar. It opens applications only on click. It does not change Spaces, window layouts or existing shortcuts. To undo, remove the two lines and reload. Existing configuration must be preserved. The current menu uses a static starter profile list, not the JSON CLI profiles; unification is a future task.
