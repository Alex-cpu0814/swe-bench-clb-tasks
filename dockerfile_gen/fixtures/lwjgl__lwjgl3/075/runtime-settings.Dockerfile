COPY <<'TESTNG_SUITE' /opt/clb/lwjgl-config/tests.xml
@TESTNG_SUITE@
TESTNG_SUITE

ENV CPATH=/testbed/modules/core/src/main/include/system:/testbed/modules/core/src/main/include/system/linux:/testbed/modules/core/src/main/include/system/libffi:/testbed/modules/core/src/main/include/system/jemalloc:/testbed/modules/core/src/main/include/system/xxhash:/testbed/modules/core/src/main/c/system/xxhash

RUN <<'ANT_SETTINGS'
#!/bin/bash
set -euo pipefail
ln -s /testbed/config/build-assets.xml /testbed/config/build-bindings.xml \
    /testbed/config/build-definitions.xml /testbed/config/linux /opt/clb/lwjgl-config/
cat > /opt/clb/lwjgl-debug-allocator.properties <<'PROPERTIES'
build.offline=true
binding.stb=false
binding.glfw=false
binding.openal=false
binding.opencl=false
binding.opengl=false
binding.opengles=false
binding.egl=false
binding.ovr=false
binding.macosx.objc=false
config=/opt/clb/lwjgl-config
jvmargs=-Dorg.lwjgl.librarypath=/testbed/libs -Dorg.lwjgl.system.allocator=system
PROPERTIES
ANT_SETTINGS
