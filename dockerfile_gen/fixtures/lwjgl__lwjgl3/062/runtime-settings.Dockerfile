COPY <<'TESTNG_SUITE' /opt/clb/lwjgl-config/tests.xml
@TESTNG_SUITE@
TESTNG_SUITE

RUN <<'ANT_SETTINGS'
#!/bin/bash
set -euo pipefail
# compile-tests includes JMH benchmarks and demos with these binding dependencies.
{
    printf '%s\n' 'build.type=release/3.2.2' 'build.offline=true'
    xmlstarlet sel -t -m '//*[starts-with(@name, "binding.")]/@name | //*[starts-with(@property, "binding.")]/@property' \
        -v . -n /testbed/config/build-bindings.xml |
        sort -u |
        awk '/^binding\.(egl|glfw|jemalloc|libdivide|llvm|openal|opencl|opengl|rpmalloc|stb|vulkan)$/ { print $0 "=true"; next }
            $0 != "binding.DISABLE_CHECKS" { print $0 "=false" }'
} > /opt/clb/lwjgl-llvm.properties
ln -s /testbed/config/build-assets.xml /testbed/config/build-bindings.xml \
    /testbed/config/build-definitions.xml /testbed/config/linux /opt/clb/lwjgl-config/ \
    && printf '%s\n' \
        'config=/opt/clb/lwjgl-config' \
        'gcc.version=11' \
        'jvmargs=-Dorg.lwjgl.librarypath=/testbed/bin/libs/native -Dorg.lwjgl.llvm.clang.libname=/usr/lib/llvm-14/lib/libclang.so' \
        >> /opt/clb/lwjgl-llvm.properties
ANT_SETTINGS
