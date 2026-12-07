mkdir -p bin/libs/java /opt/clb
# The dependency versions are declared by this Base's update-dependencies.xml.
while read -r checksum name artifact; do
    curl -fsSL --retry 3 --retry-all-errors --connect-timeout 30 \
        -o "bin/libs/java/${name}" "https://repo.maven.apache.org/maven2/${artifact}"
    printf '%s  %s\n' "$checksum" "bin/libs/java/${name}" | sha256sum -c -
done <<'MAVEN_ARTIFACTS'
766ad2a0783f2687962c8ad74ceecc38a28b9f72a2d085ee438b7813e928d0c7 jsr305.jar com/google/code/findbugs/jsr305/3.0.2/jsr305-3.0.2.jar
e0de160b129b2414087e01fe845609cd55caec6820cfd4d0c90fabcc7bdb8c1e jcommander.jar com/beust/jcommander/1.72/jcommander-1.72.jar
0d462f670c3a5ccd471991b120043f84a1943394df291dec9564cdc29cabe384 testng.jar org/testng/testng/6.13.1/testng-6.13.1.jar
29966f32b42c44601dba04602bab30d1f341bf7b79d6c07b8287ebd0db63cfac joml.jar org/joml/joml/1.9.9/joml-1.9.9.jar
MAVEN_ARTIFACTS

curl -fsSL --retry 3 --retry-all-errors --connect-timeout 30 -o /tmp/kotlin-compiler.zip \
    https://github.com/JetBrains/kotlin/releases/download/v1.2.71/kotlin-compiler-1.2.71.zip
echo 'e48292fdfed42f44230bc01f92ffd17002101d8c5aeedfa3dba3cb29c5b6ea7b  /tmp/kotlin-compiler.zip' | sha256sum -c -
unzip -q /tmp/kotlin-compiler.zip -d bin/libs
rm /tmp/kotlin-compiler.zip
test "$(cat bin/libs/kotlinc/build.txt)" = "1.2.71-release-64"
chmod +x bin/libs/kotlinc/bin/*

# Prepare third-party static archives for the project's native build.
git init /opt/dyncall
git -C /opt/dyncall fetch --depth=1 --no-tags https://github.com/LWJGL-CI/dyncall.git 42de4c57115e34e8734c5b0c0e2cbe03244ab7b6
git -C /opt/dyncall checkout --detach FETCH_HEAD
test "$(git -C /opt/dyncall rev-parse HEAD)" = "42de4c57115e34e8734c5b0c0e2cbe03244ab7b6"
find /opt/dyncall -path /opt/dyncall/.git -prune -o -type f \
    \( -name '*.sh' -o -name '*.in' -o -name '*.mk' -o -name 'configure' -o -name 'Makefile*' \) \
    -exec sed -i 's/\r$//' {} +
(
    cd /opt/dyncall
    ./configure
    make -j2
)
mkdir -p bin/libs/linux/x64
cp /opt/dyncall/{dyncall/libdyncall_s.a,dyncallback/libdyncallback_s.a,dynload/libdynload_s.a} \
    bin/libs/linux/x64/
rm -rf /opt/dyncall
