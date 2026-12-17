#!/bin/bash
# Launch an app with a Vulkan layer that makes a non-conformant dev Mesa driver
# (conformanceVersion 0.0.0.0, e.g. Asahi) visible to wgpu. Copy to
# ~/.local/bin/<app> and set APP below.
APP="$HOME/Applications/JelliumDesktop.AppImage"
export VK_ADD_LAYER_PATH="$HOME/.local/share/vk-conformance-fix${VK_ADD_LAYER_PATH:+:$VK_ADD_LAYER_PATH}"
export VK_INSTANCE_LAYERS="VK_LAYER_LOCAL_conformance_fix${VK_INSTANCE_LAYERS:+:$VK_INSTANCE_LAYERS}"
exec "$APP" "$@"
