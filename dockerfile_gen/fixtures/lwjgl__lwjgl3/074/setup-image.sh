mkdir -p libs/linux/x64 /opt/clb
# Versions from this Base's update-dependencies.xml.
while read -r checksum name artifact; do
    curl -fsSL --retry 3 --retry-all-errors --connect-timeout 30 \
        -o "libs/${name}" "https://repo.maven.apache.org/maven2/${artifact}"
    printf '%s  %s\n' "$checksum" "libs/${name}" | sha256sum -c -
done <<'MAVEN_ARTIFACTS'
a7313fcfde070930e40ec79edf3c5948cf34e4f0d25cb3a09f9963d8bdd84113 jcommander.jar com/beust/jcommander/1.48/jcommander-1.48.jar
0811dcf08fe329ef5d4d37d51a6a00032697e7f54ba84c6687bbf7cd39d29fec testng.jar org/testng/testng/6.8.21/testng-6.8.21.jar
MAVEN_ARTIFACTS

# Same compiler build as Base, from JetBrains' official release archive.
curl -fsSL --retry 3 --retry-all-errors --connect-timeout 30 \
    https://github.com/JetBrains/kotlin/releases/download/build-1.0.0-beta-1103/kotlin-compiler-1.0.0-beta-1103.zip \
    -o /tmp/kotlin-compiler.zip
echo '7636819143d5c7332f5fa5c29c1b7701c861ae6541e02a1ccae10af6ac90c980  /tmp/kotlin-compiler.zip' | sha256sum -c -
unzip -q /tmp/kotlin-compiler.zip -d libs
rm /tmp/kotlin-compiler.zip
test "$(cat libs/kotlinc/build.txt)" = "1.0.0-beta-1103"
chmod +x libs/kotlinc/bin/*
touch libs/touch.txt

# Third-party archive only; Ant compiles LWJGL Java/JNI code during evaluation.
cp /usr/lib/x86_64-linux-gnu/libffi.a libs/linux/x64/
