COPY <<'TESTNG_SUITE' /opt/clb/lwjgl-config/tests.xml
@TESTNG_SUITE@
TESTNG_SUITE

# The Base normalizes some relative include paths against the project root.
ENV CPATH=/testbed/modules/lwjgl/core/src/main/c/dyncall:/testbed/modules/lwjgl/opengles/src/main/c:/testbed/modules/lwjgl/par/src/main/c:/testbed/modules/lwjgl/rpmalloc/src/main/c:/testbed/modules/lwjgl/sse/src/main/c:/testbed/modules/lwjgl/yoga/src/main/c

RUN <<'ANT_SETTINGS'
#!/bin/bash
set -euo pipefail
# The Base's forEachBinding compiles every module with tests, even for false flags.
# EGL/GLES supplies the OpenCL interoperability templates those tests depend on.
{
    printf '%s\n' 'build.type=release/3.2.0' 'build.offline=true'
    xmlstarlet sel -t -m '//*[starts-with(@name, "binding.")]/@name | //*[starts-with(@property, "binding.")]/@property' \
        -v . -n /testbed/config/build-bindings.xml |
        sort -u |
        awk '/^binding\.(egl|opencl|opengles|openvr|par|rpmalloc|sse|yoga)$/ { print $0 "=true"; next }
            $0 != "binding.DISABLE_CHECKS" { print $0 "=false" }'
} > /opt/clb/lwjgl-openvr.properties
ln -s /testbed/config/build-assets.xml /testbed/config/build-bindings.xml \
    /testbed/config/build-definitions.xml /testbed/config/linux /opt/clb/lwjgl-config/
printf '%s\n' \
    'config=/opt/clb/lwjgl-config' \
    'gcc.version=11' \
    'jvmargs=-Dorg.lwjgl.librarypath=/testbed/bin/libs' \
    >> /opt/clb/lwjgl-openvr.properties
ANT_SETTINGS
