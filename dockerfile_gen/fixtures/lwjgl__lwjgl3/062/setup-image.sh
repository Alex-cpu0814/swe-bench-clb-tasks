mkdir -p bin/libs/java /opt/clb
# Versions and checksums match the dependencies used for this Base revision.
while read -r checksum name artifact; do
    curl -fsSL --retry 3 --retry-all-errors --connect-timeout 30 \
        -o "bin/libs/java/${name}" "https://repo.maven.apache.org/maven2/${artifact}"
    printf '%s  %s\n' "$checksum" "bin/libs/java/${name}" | sha256sum -c -
done <<'MAVEN_ARTIFACTS'
766ad2a0783f2687962c8ad74ceecc38a28b9f72a2d085ee438b7813e928d0c7 jsr305.jar com/google/code/findbugs/jsr305/3.0.2/jsr305-3.0.2.jar
e0de160b129b2414087e01fe845609cd55caec6820cfd4d0c90fabcc7bdb8c1e jcommander.jar com/beust/jcommander/1.72/jcommander-1.72.jar
7266b68b9668ea0c4e86e384fd72ccaa29a20a2538b20c586fd3902f008b114e testng.jar org/testng/testng/6.14.3/testng-6.14.3.jar
324005d2d924de9003c75627eea2123cc5a1e6905e01510cc5948b0978bf4709 joml.jar org/joml/joml/1.9.16/joml-1.9.16.jar
79aecd73ffb5d95d88b1ac36b505fa30ae3e83788e936838e2be9a51074fd2dd jmh-core.jar org/openjdk/jmh/jmh-core/1.21/jmh-core-1.21.jar
c5636ecbc617732f5acf41f94521cf6ae4f5bc6ad3512e82416fbbaabe805fe5 jmh-generator-annprocess.jar org/openjdk/jmh/jmh-generator-annprocess/1.21/jmh-generator-annprocess-1.21.jar
df26cc58f235f477db07f753ba5a3ab243ebe5789d9f89ecf68dd62ea9a66c28 jopt-simple.jar net/sf/jopt-simple/jopt-simple/5.0.4/jopt-simple-5.0.4.jar
1e56d7b058d28b65abd256b8458e3885b674c1d588fa43cd7d1cbb9c7ef2b308 commons-math3.jar org/apache/commons/commons-math3/3.6.1/commons-math3-3.6.1.jar
MAVEN_ARTIFACTS

curl -fsSL --retry 3 --retry-all-errors --connect-timeout 30 -o /tmp/kotlin-compiler.zip \
    https://github.com/JetBrains/kotlin/releases/download/v1.3.50/kotlin-compiler-1.3.50.zip
echo '69424091a6b7f52d93eed8bba2ace921b02b113dbb71388d704f8180a6bdc6ec  /tmp/kotlin-compiler.zip' | sha256sum -c -
unzip -q /tmp/kotlin-compiler.zip -d bin/libs
rm /tmp/kotlin-compiler.zip
test "$(cat bin/libs/kotlinc/build.txt)" = "1.3.50-release-112"
chmod +x bin/libs/kotlinc/bin/*

# This third-party static library is required by the stock native build.
git init /opt/dyncall
git -C /opt/dyncall fetch --depth=1 --no-tags https://github.com/LWJGL-CI/dyncall.git 42de4c57115e34e8734c5b0c0e2cbe03244ab7b6
git -C /opt/dyncall checkout --detach FETCH_HEAD
test "$(git -C /opt/dyncall rev-parse HEAD)" = "42de4c57115e34e8734c5b0c0e2cbe03244ab7b6"
# The pinned mirror uses CRLF in its configure and make files.
find /opt/dyncall -path /opt/dyncall/.git -prune -o -type f \
    \( -name '*.sh' -o -name '*.in' -o -name '*.mk' -o -name 'configure' -o -name 'Makefile*' \) \
    -exec sed -i 's/\r$//' {} +
(
    cd /opt/dyncall
    ./configure
    make -j2
)
mkdir -p bin/libs/native/linux/x64/org/lwjgl
cp /opt/dyncall/{dyncall/libdyncall_s.a,dyncallback/libdyncallback_s.a,dynload/libdynload_s.a} \
    bin/libs/native/linux/x64/org/lwjgl/
cp /usr/lib/x86_64-linux-gnu/libffi_pic.a bin/libs/native/linux/x64/org/lwjgl/libffi.a
rm -rf /opt/dyncall

