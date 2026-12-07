"""Generation settings for the two Java–C cohorts."""

import json
import re
import xml.etree.ElementTree as ET
from importlib.resources import files

from .constants import REMOVE_ORIGIN_HEAD

COHORTS = {"java_author11", "java_upstream11"}
LWJGL_FIXTURES = files(__package__) / "fixtures" / "lwjgl__lwjgl3"
FOCAL_GIT_CLEANUP = "# Git 2.25.1 can fail during gc if origin/HEAD is left dangling.\n" + REMOVE_ORIGIN_HEAD
MDSPLUS_APT_SETUP = r'''RUN printf '%s\n' \
    'Acquire::Retries "5";' \
    'APT::Install-Recommends "false";' \
    > /etc/apt/apt.conf.d/99-clb-downloads \
    && apt-get update \
    && apt-get install -y ca-certificates \
    && sed -i 's|http://|https://|g' /etc/apt/sources.list'''
JUNIXSOCKET_81_BUILD_OPTIONS = r"""-pl junixsocket-native-common,junixsocket-native-custom -am \
        -Djunixsocket.custom.arch=amd64-Linux-clang-jni \
        '-Djunixsocket.native.clang.c.options=-Werror -Wall -Wextra -pedantic -Wno-unused-parameter -fno-strict-overflow -std=c11 -Xcrossclang-with-and-without-lc' \
        -Dcheckstyle.skip=true -Dmaven.javadoc.skip=true -Djacoco.skip=true \
        -Dpmd.skip=true -Dcpd.skip=true -Dlicense.skip=true \
        -Dspotbugs.disabled=true -Dspotbugs.skip=true \
        -DskipTests clean install"""
JUNIXSOCKET_81_TEST_OPTIONS = r"""-f junixsocket-common/pom.xml \
        -Djunixsocket.custom.arch=amd64-Linux-clang-jni -Djacoco.skip=true \
        -Djunixsocket.test.legacyLauncher=/opt/tools/qemu-x86_64-static \
        -Djunixsocket.test.legacyRoot=/opt/legacy test"""
JUNIXSOCKET_81_TEST_COMMAND = (
    "mvn -B -o -ntp -Dstyle.color=never "
    + JUNIXSOCKET_81_TEST_OPTIONS.replace("\\\n        ", "")
)

JUNIXSOCKET_140_BUILD_OPTIONS = r"""-Dretrolambda=false -Dignorant \
        -pl junixsocket-native-common,junixsocket-native-custom -am -DskipTests clean install"""
JUNIXSOCKET_140_TEST_OPTIONS = "-Dretrolambda=false -pl junixsocket-common test"
MAVEN_METHOD_TEST_COMMANDS = {
    "kohlschutter__junixsocket-81": JUNIXSOCKET_81_TEST_COMMAND,
    "kohlschutter__junixsocket-140": f"mvn -B -o -ntp -Dstyle.color=never {JUNIXSOCKET_140_TEST_OPTIONS}",
}


def render_testng_suite(
    test_nodes, *, suite_name="LWJGL Vulkan evaluation", test_name="Vulkan framebuffer",
    dtd_url="https://testng.org/testng-1.0.dtd",
):
    """Select the requested methods using LWJGL's Ant suite input."""
    if not test_nodes or len(set(test_nodes)) != len(test_nodes):
        raise ValueError("Expected distinct TestNG test methods")
    suite = ET.Element("suite", name=suite_name)
    test = ET.SubElement(suite, "test", name=test_name)
    classes = ET.SubElement(test, "classes")
    methods_by_class = {}
    for node in test_nodes:
        if not re.fullmatch(r"(?:[\w$]+\.)+[\w$]+::[\w$]+", node):
            raise ValueError(f"Expected a class::method TestNG selector: {node}")
        class_name, method = node.split("::")
        if class_name not in methods_by_class:
            test_class = ET.SubElement(classes, "class", name=class_name)
            methods_by_class[class_name] = ET.SubElement(test_class, "methods")
        ET.SubElement(methods_by_class[class_name], "include", name=method)
    ET.indent(suite, space="    ")
    return f'<!DOCTYPE suite SYSTEM "{dtd_url}">\n' + ET.tostring(suite, encoding="unicode")


def junixsocket_timeout_recipe(warmup_test):
    return {
        "base_image": "docker.io/library/maven:3.9.9-eclipse-temurin-17-focal@sha256:45ddc84a2e7f75ab7faf290085a0292dd8adc5e7674a89231f6a879b60f4358d",
        "system_packages": ("build-essential", "clang", "python3", "python-is-python3"),
        "environment_setup": "ENV LANG=C.UTF-8 LC_ALL=C.UTF-8",
        "before_remote_remove": FOCAL_GIT_CLEANUP,
        "project_setup": rf"""mvn -B -Prelease-native \
    -pl junixsocket-native-common,junixsocket-native-custom -am clean install \
    -Dmaven.test.skip=true \
    -Djunixsocket.custom.arch=amd64-Linux-clang-jni \
    -Djunixsocket.custom.shaded=default
mvn -B -f junixsocket-common/pom.xml test '-Dtest=SoTimeoutTest#{warmup_test}'
rm -rf /root/.m2/repository/com/kohlschutter/junixsocket
git clean -fdx
mkdir -p /benchmark /inputs /results""",
    }


JEP_APT_SETUP = r'''RUN printf '%s\n' \
    'Acquire::Retries "5";' \
    'APT::Install-Recommends "false";' \
    > /etc/apt/apt.conf.d/99-clb-downloads \
    && sed -i 's|http://|https://|g' /etc/apt/sources.list'''

JEP_SYSTEM_PACKAGES = (
    "curl", "file", "g++", "gcc", "make", "patch", "tar", "xz-utils", "zlib1g-dev",
    "libbz2-dev", "libffi-dev", "liblzma-dev", "libncurses5-dev", "libreadline-dev",
    "libsqlite3-dev", "libssl-dev", "tk-dev", "uuid-dev",
)


IMAGE_RECIPES = {
    "uclouvain__openjpeg-579": {
        "base_image": "mcr.microsoft.com/devcontainers/base:bookworm@sha256:3aacff4130e6cf04709f9cab1d7a6d3e1cc4bff6202bc61611831a18d3755673",
        "system_packages": (
            "cmake", "curl", "default-jdk-headless", "g++-multilib", "gcc-multilib",
            "make", "python3", "python-is-python3",
        ),
        "apt_setup": r'''RUN printf '%s\n' \
    'Acquire::Retries "5";' \
    'APT::Install-Recommends "false";' \
    > /etc/apt/apt.conf.d/99-clb-downloads \
    && sed -i 's|http://deb.debian.org/|https://deb.debian.org/|g' /etc/apt/sources.list.d/debian.sources''',
        "apt_install_attempts": 4,
        "environment_setup": "ENV LANG=C.UTF-8 LC_ALL=C.UTF-8",
        "project_setup": r'''mkdir -p /opt/openjpeg-data/input/nonregression
touch /opt/openjpeg-data/README-OPJ-Data
curl --fail --location --retry 3 \
    https://raw.githubusercontent.com/uclouvain/openjpeg-data/68b30b7f390b852106fb5ee2cf1dbc8628a2feaf/input/nonregression/issue571.tif \
    --output /opt/openjpeg-data/input/nonregression/issue571.tif
echo '1c9dcd1801aac971759da985661bf074beb4c3a19c6ac4dbd8a0775f7f018e44  /opt/openjpeg-data/input/nonregression/issue571.tif' | sha256sum -c -

cmake -S /testbed -B /opt/openjpeg-build \
    -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_FLAGS=-m32 \
    -DCMAKE_EXE_LINKER_FLAGS=-m32 -DCMAKE_SHARED_LINKER_FLAGS=-m32 \
    -DBUILD_SHARED_LIBS=OFF -DBUILD_CODEC=ON -DBUILD_THIRDPARTY=ON \
    -DBUILD_TESTING=ON -DOPJ_DATA_ROOT=/opt/openjpeg-data
cmake --build /opt/openjpeg-build --parallel "$(nproc)"''',
    },
    "ninia__jep-9": {
        "base_image": "docker.io/library/eclipse-temurin:8-jdk-jammy@sha256:d57e5d0e3e5dd4cabb74feccfdb36249a58c76a3354a33ee8737813df93b7e0d",
        "apt_setup": JEP_APT_SETUP,
        "apt_install_attempts": 4,
        "system_packages": JEP_SYSTEM_PACKAGES,
        "environment_setup": "ENV PATH=/opt/python-2.7.18/bin:${PATH}\nENV LANG=C.UTF-8 LC_ALL=C.UTF-8",
        "project_setup": r'''curl --retry 3 -fsSL https://www.python.org/ftp/python/2.7.18/Python-2.7.18.tgz -o /tmp/Python-2.7.18.tgz
echo 'da3080e3b488f648a3d7a4560ddee895284c3380b11d6de75edb986526b9a814  /tmp/Python-2.7.18.tgz' | sha256sum -c -
mkdir -p /tmp/python-src
tar -xzf /tmp/Python-2.7.18.tgz -C /tmp/python-src --strip-components=1
(
    cd /tmp/python-src
    ./configure --prefix=/opt/python-2.7.18 --enable-shared
    make -j"$(nproc)"
    make install
)
echo /opt/python-2.7.18/lib > /etc/ld.so.conf.d/python-2.7.18.conf
ldconfig
ln -sf /opt/python-2.7.18/bin/python2.7 /usr/local/bin/python
python -m ensurepip

numpy_wheel=numpy-1.16.6-cp27-cp27m-manylinux1_x86_64.whl
curl --retry 3 -fsSL "https://files.pythonhosted.org/packages/be/2d/435fa0231f29a6ee34178be7a66910ac0b2c7badd9c36bffc0d0cf327fce/$numpy_wheel" -o "/tmp/$numpy_wheel"
printf 'd3c5377c6122de876e695937ef41ffee5d2831154c5e4856481b93406cdfeecb  /tmp/%s\n' "$numpy_wheel" | sha256sum -c -
python -m pip install --no-cache-dir --no-index --no-deps "/tmp/$numpy_wheel"
ln -s "$(python -c 'import numpy; print(numpy.get_include())')/numpy" /usr/local/include/numpy
rm -rf /tmp/Python-2.7.18.tgz /tmp/python-src "/tmp/$numpy_wheel"''',
    },
    "ninia__jep-79": {
        "base_image": "centos:centos7.9.2009@sha256:dead07b4d8ed7e29e98de0f4504d87e8880d4347859d839686a31da35a3b532f",
        "install_apt_packages": False,
        "shallow_checkout": True,
        "environment_setup": (files(__package__) / "fixtures/ninia__jep/093/environment.Dockerfile").read_text(encoding="utf-8").rstrip(),
        "project_setup": "",
    },
    "ninia__jep-77": {
        "base_image": "docker.io/library/eclipse-temurin:8-jdk-jammy@sha256:d57e5d0e3e5dd4cabb74feccfdb36249a58c76a3354a33ee8737813df93b7e0d",
        "apt_setup": JEP_APT_SETUP,
        "apt_install_attempts": 4,
        "system_packages": JEP_SYSTEM_PACKAGES,
        "environment_setup": (
            "ENV PATH=/opt/python-3.5.3/bin:/opt/java/openjdk/bin:${PATH}\n"
            "ENV LD_LIBRARY_PATH=/opt/python-3.5.3/lib"
        ),
        "project_setup": r'''curl -fsSL https://www.python.org/ftp/python/3.5.3/Python-3.5.3.tgz -o /tmp/Python-3.5.3.tgz
echo 'd8890b84d773cd7059e597dbefa510340de8336ec9b9e9032bf030f19291565a  /tmp/Python-3.5.3.tgz' | sha256sum -c -
mkdir -p /tmp/python-src
tar -xzf /tmp/Python-3.5.3.tgz -C /tmp/python-src --strip-components=1
(
    cd /tmp/python-src
    ./configure --prefix=/opt/python-3.5.3 --enable-shared
    make -j"$(nproc)"
    make install
)
echo /opt/python-3.5.3/lib > /etc/ld.so.conf.d/python-3.5.3.conf
ldconfig
rm -rf /tmp/Python-3.5.3.tgz /tmp/python-src
mkdir -p /benchmark /inputs /results''',
        "runtime_settings": "RUN ln -s /opt/python-3.5.3/bin/python3.5 /usr/local/bin/python",
    },
    "ninia__jep-40": {
        "base_image": "docker.io/library/eclipse-temurin:8-jdk-jammy@sha256:d57e5d0e3e5dd4cabb74feccfdb36249a58c76a3354a33ee8737813df93b7e0d",
        "shallow_checkout": True,
        "apt_setup": JEP_APT_SETUP,
        "apt_install_attempts": 4,
        "system_packages": JEP_SYSTEM_PACKAGES,
        "environment_setup": (
            "ENV JAVA_HOME=/opt/java/openjdk LANG=C.UTF-8 LC_ALL=C.UTF-8\n"
            "ENV PATH=/opt/python-3.5.3/bin:${JAVA_HOME}/bin:${PATH}\n"
            "ENV LD_LIBRARY_PATH=/opt/python-3.5.3/lib\n\n"
            r'''RUN curl -fsSL https://www.python.org/ftp/python/3.5.3/Python-3.5.3.tgz -o /tmp/Python-3.5.3.tgz \
    && echo 'd8890b84d773cd7059e597dbefa510340de8336ec9b9e9032bf030f19291565a  /tmp/Python-3.5.3.tgz' | sha256sum -c - \
    && mkdir -p /tmp/python-src \
    && tar -xzf /tmp/Python-3.5.3.tgz -C /tmp/python-src --strip-components=1 \
    && (cd /tmp/python-src && ./configure --prefix=/opt/python-3.5.3 --enable-shared && make -j"$(nproc)" && make install) \
    && echo /opt/python-3.5.3/lib > /etc/ld.so.conf.d/python-3.5.3.conf \
    && ldconfig \
    && ln -sf /opt/python-3.5.3/bin/python3.5 /usr/local/bin/python \
    && ln -sf /opt/python-3.5.3/bin/python3.5 /usr/local/bin/python3 \
    && rm -rf /tmp/Python-3.5.3.tgz /tmp/python-src'''
        ),
        "project_setup": "",
    },
    "ninia__jep-17": {
        "base_image": "docker.io/library/eclipse-temurin:8-jdk-jammy@sha256:d57e5d0e3e5dd4cabb74feccfdb36249a58c76a3354a33ee8737813df93b7e0d",
        "shallow_checkout": True,
        "apt_setup": JEP_APT_SETUP,
        "apt_install_attempts": 4,
        "system_packages": JEP_SYSTEM_PACKAGES,
        "environment_setup": (
            "ENV JAVA_HOME=/opt/java/openjdk LANG=C.UTF-8 LC_ALL=C.UTF-8\n"
            "ENV PATH=/opt/python-3.4.10/bin:${JAVA_HOME}/bin:${PATH}\n"
            "ENV LD_LIBRARY_PATH=/opt/python-3.4.10/lib\n\n"
            r'''RUN curl -fsSL https://www.python.org/ftp/python/3.4.10/Python-3.4.10.tgz -o /tmp/Python-3.4.10.tgz \
    && echo '217757699249ab432571b381386d441e12b433100ab5f908051fcb7cced2539d  /tmp/Python-3.4.10.tgz' | sha256sum -c - \
    && mkdir -p /tmp/python-src \
    && tar -xzf /tmp/Python-3.4.10.tgz -C /tmp/python-src --strip-components=1 \
    && (cd /tmp/python-src && ./configure --prefix=/opt/python-3.4.10 --enable-shared && make -j"$(nproc)" && make install) \
    && echo /opt/python-3.4.10/lib > /etc/ld.so.conf.d/python-3.4.10.conf \
    && ldconfig \
    && ln -sf /opt/python-3.4.10/bin/python3.4 /usr/local/bin/python \
    && ln -sf /opt/python-3.4.10/bin/python3.4 /usr/local/bin/python3 \
    && rm -rf /tmp/Python-3.4.10.tgz /tmp/python-src'''
        ),
        "project_setup": "",
    },
    "ninia__jep-22": {
        "base_image": "docker.io/library/eclipse-temurin:8-jdk-jammy@sha256:d57e5d0e3e5dd4cabb74feccfdb36249a58c76a3354a33ee8737813df93b7e0d",
        "shallow_checkout": True,
        "apt_setup": JEP_APT_SETUP,
        "apt_install_attempts": 4,
        "system_packages": JEP_SYSTEM_PACKAGES,
        "environment_setup": (
            "ENV JAVA_HOME=/opt/java/openjdk LANG=C.UTF-8 LC_ALL=C.UTF-8\n"
            "ENV PATH=/opt/python-3.4.10/bin:${JAVA_HOME}/bin:${PATH}\n"
            "ENV LD_LIBRARY_PATH=/opt/python-3.4.10/lib\n\n"
            r'''RUN curl -fsSL https://www.python.org/ftp/python/3.4.10/Python-3.4.10.tgz -o /tmp/Python-3.4.10.tgz \
    && echo '217757699249ab432571b381386d441e12b433100ab5f908051fcb7cced2539d  /tmp/Python-3.4.10.tgz' | sha256sum -c - \
    && mkdir -p /tmp/python-src \
    && tar -xzf /tmp/Python-3.4.10.tgz -C /tmp/python-src --strip-components=1 \
    && (cd /tmp/python-src && ./configure --prefix=/opt/python-3.4.10 --enable-shared && make -j"$(nproc)" && make install) \
    && echo /opt/python-3.4.10/lib > /etc/ld.so.conf.d/python-3.4.10.conf \
    && ldconfig \
    && ln -sf /opt/python-3.4.10/bin/python3.4 /usr/local/bin/python \
    && ln -sf /opt/python-3.4.10/bin/python3.4 /usr/local/bin/python3 \
    && rm -rf /tmp/Python-3.4.10.tgz /tmp/python-src'''
        ),
        "project_setup": "",
    },
    "kohlschutter__junixsocket-116": {
        "base_image": "docker.io/library/maven:3.9.9-eclipse-temurin-17@sha256:f58d59b6273e785ac0a4477f6e9b5ba1d7731c75b906c0f7b34076f1851318cc",
        "system_packages": ("build-essential", "clang", "python3", "python-is-python3"),
        "environment_setup": "ENV LANG=C.UTF-8 LC_ALL=C.UTF-8",
        "project_setup": r"""mvn -B -Puse-snapshots,release-native \
    -pl junixsocket-native-custom -am clean install -DskipTests \
    -Djunixsocket.custom.arch=amd64-Linux-clang-jni \
    -Djunixsocket.custom.shaded=default
mvn -B -Puse-snapshots -pl junixsocket-common -am test \
    '-Dtest=AFUNIXSocketAddressTest' -Dsurefire.failIfNoSpecifiedTests=false
rm -rf /root/.m2/repository/com/kohlschutter/junixsocket
git clean -fdx
mkdir -p /benchmark /inputs /results""",
    },
    "kohlschutter__junixsocket-97": {
        "base_image": "docker.io/library/maven:3.9.9-eclipse-temurin-17-focal@sha256:45ddc84a2e7f75ab7faf290085a0292dd8adc5e7674a89231f6a879b60f4358d",
        "system_packages": ("build-essential", "clang", "python3", "python-is-python3"),
        "environment_setup": "ENV LANG=C.UTF-8 LC_ALL=C.UTF-8\n\nARG FIX_COMMIT=2f8f096b84fba1ae26058d41cc03df47719379df",
        "before_remote_remove": FOCAL_GIT_CLEANUP,
        "project_setup": r"""warm_maven_dependencies() {
    mvn -B -Prelease-native \
        -pl junixsocket-native-common,junixsocket-native-custom -am clean install \
        -Dmaven.test.skip=true \
        -Djunixsocket.custom.arch=amd64-Linux-clang-jni \
        -Djunixsocket.custom.shaded=default
    mvn -B -f junixsocket-common/pom.xml package -Dmaven.test.skip=true
}

(
    git init /tmp/dependency-warmup
    cd /tmp/dependency-warmup
    git remote add origin "$REPO_URL"
    git fetch --depth 1 origin "$FIX_COMMIT"
    git checkout --detach FETCH_HEAD
    warm_maven_dependencies
)
rm -rf /tmp/dependency-warmup /root/.m2/repository/com/kohlschutter/junixsocket

warm_maven_dependencies
rm -rf /root/.m2/repository/com/kohlschutter/junixsocket
git clean -fdx
mkdir -p /benchmark /inputs /results""",
    },
    "kohlschutter__junixsocket-case160-90": junixsocket_timeout_recipe("testSocketTimeoutException"),
    "kohlschutter__junixsocket-case161-90": junixsocket_timeout_recipe("issue14Pass"),
    "kohlschutter__junixsocket-81": {
        "base_stages": """FROM centos@sha256:a93df2e96e07f56ea48f215425c6f1673ab922927894595bb5c0ee4c5a955133 AS legacy
FROM docker.io/library/maven:3.9.9-eclipse-temurin-17-focal@sha256:45ddc84a2e7f75ab7faf290085a0292dd8adc5e7674a89231f6a879b60f4358d AS maven_tools""",
        "base_image": "ubuntu:16.04@sha256:1f1a2d56de1d604801a9671f301190704c25d604a416f59e03c04f5c6ffee0d6",
        "before_remote_remove": "# Git 2.7.4 can leave origin/HEAD dangling after remote removal.\n" + REMOVE_ORIGIN_HEAD,
        "apt_setup": r'''RUN printf '%s\n' \
    'Acquire::Check-Valid-Until "false";' \
    'Acquire::Retries "5";' \
    'Acquire::http::Pipeline-Depth "0";' \
    'APT::Install-Recommends "false";' \
    > /etc/apt/apt.conf.d/99-clb-archive \
    && sed -i 's|http://security.ubuntu.com/ubuntu|http://archive.ubuntu.com/ubuntu|g' /etc/apt/sources.list \
    && apt-get update \
    && apt-get install -y apt-transport-https ca-certificates \
    && sed -i 's|http://|https://|g' /etc/apt/sources.list''',
        "system_packages": ("clang", "gcc", "libc6-dev", "binutils", "xz-utils", "python3", "curl"),
        "environment_setup": r'''COPY --from=legacy / /opt/legacy/
COPY --from=maven_tools /opt/java/openjdk /opt/jdk17
COPY --from=maven_tools /usr/share/maven /opt/maven

RUN <<'EOF_b1406053c7c0'
#!/bin/bash
set -euo pipefail
mkdir -p /opt/tools
curl -fL --retry 3 --connect-timeout 30 -o /opt/tools/qemu-x86_64-static https://github.com/multiarch/qemu-user-static/releases/download/v7.2.0-1/qemu-x86_64-static
echo '7132ffd39aef71c26d3344cc0c7dffc530e10e3e720c58c8279a97ef6fdd7784  /opt/tools/qemu-x86_64-static' | sha256sum -c -
chmod 0755 /opt/tools/qemu-x86_64-static
EOF_b1406053c7c0

ENV JAVA_HOME=/opt/jdk17
ENV PATH=${JAVA_HOME}/bin:/opt/maven/bin:${PATH}
ENV LANG=C.UTF-8 LC_ALL=C.UTF-8''',
        "project_setup": rf'''mkdir -p /inputs /results /tmp/dependency-warmup
/opt/tools/qemu-x86_64-static -L /opt/legacy /opt/legacy/lib64/libc.so.6
/opt/tools/qemu-x86_64-static -L /opt/legacy "$JAVA_HOME/bin/java" -Xint -Xmx64m -XX:+UseSerialGC -XX:ActiveProcessorCount=2 -version
git archive HEAD | tar -x -C /tmp/dependency-warmup
(
    cd /tmp/dependency-warmup
    mvn -B -ntp {JUNIXSOCKET_81_BUILD_OPTIONS}
    mvn -B -ntp {JUNIXSOCKET_81_TEST_OPTIONS} \
        '-Dtest=org.newsclub.net.unix.AFUNIXSocketAddressTest#testPort'
)
rm -rf /tmp/dependency-warmup /root/.m2/repository/com/kohlschutter/junixsocket''',
    },
    "kohlschutter__junixsocket-140": {
        "base_image": "docker.io/library/maven:3.9.9-eclipse-temurin-17-focal@sha256:45ddc84a2e7f75ab7faf290085a0292dd8adc5e7674a89231f6a879b60f4358d",
        "apt_setup": r'''RUN printf '%s\n' \
    'Acquire::Retries "5";' \
    'APT::Install-Recommends "false";' \
    > /etc/apt/apt.conf.d/99-clb-downloads \
    && sed -Ei 's#http://(archive\.ubuntu\.com|security\.ubuntu\.com)/ubuntu#https://mirrors.aliyun.com/ubuntu#g' /etc/apt/sources.list''',
        "system_packages": ("build-essential", "clang"),
        "environment_setup": r'''ENV LANG=C.UTF-8 LC_ALL=C.UTF-8

RUN <<'EOF_b1406053c7c0'
#!/bin/bash
set -euo pipefail
# Base references 1.6.4-SNAPSHOT. Build its parent from the corresponding upstream revision.
git clone --quiet https://github.com/kohlschutter/kohlschutter-parent.git /tmp/kohlschutter-parent
git -C /tmp/kohlschutter-parent checkout --quiet --detach 32f6bf05c8eb14c33159c0f9fea3451dc3b20468
mvn -B -ntp -f /tmp/kohlschutter-parent/pom.xml -Dretrolambda=false -Dignorant -DskipTests install
rm -rf /tmp/kohlschutter-parent
EOF_b1406053c7c0''',
        "before_remote_remove": FOCAL_GIT_CLEANUP,
        "project_setup": rf'''git clone --quiet --shared /testbed /tmp/dependency-warmup
(
    cd /tmp/dependency-warmup
    mvn -B -ntp {JUNIXSOCKET_140_BUILD_OPTIONS}
    mvn -B -ntp {JUNIXSOCKET_140_TEST_OPTIONS} \
        '-Dtest=org.newsclub.net.unix.domain.SocketAddressTest#testPort'
)
rm -rf /tmp/dependency-warmup /root/.m2/repository/com/kohlschutter/junixsocket''',
    },
    "kohlschutter__junixsocket-135": {
        "base_image": "docker.io/library/maven:3.9.9-eclipse-temurin-17-focal@sha256:45ddc84a2e7f75ab7faf290085a0292dd8adc5e7674a89231f6a879b60f4358d",
        "system_packages": ("build-essential", "clang", "python3", "python-is-python3"),
        "environment_setup": "ENV LANG=C.UTF-8 LC_ALL=C.UTF-8",
        "before_remote_remove": FOCAL_GIT_CLEANUP,
        "project_setup": r'''mvn -B -Prelease-native \
    -pl junixsocket-native-custom,junixsocket-jetty -am clean install \
    -DskipTests \
    -Djunixsocket.custom.arch=amd64-Linux-clang-jni \
    -Djunixsocket.custom.shaded=default
mvn -B -f junixsocket-jetty/pom.xml test '-Dtest=UnixDomainTest#testHTTPOverUnixDomain'
rm -rf /root/.m2/repository/com/kohlschutter/junixsocket
git clean -fdx
mkdir -p /benchmark /inputs /results''',
    },
    "lwjgl__lwjgl3-418": {
        "base_image": "mirror.gcr.io/library/eclipse-temurin:8-jdk-jammy@sha256:d57e5d0e3e5dd4cabb74feccfdb36249a58c76a3354a33ee8737813df93b7e0d",
        "apt_setup": r'''RUN printf '%s\n' \
    'Acquire::Retries "5";' \
    'Acquire::Languages "none";' \
    'APT::Install-Recommends "false";' \
    > /etc/apt/apt.conf.d/99-clb-downloads \
    && printf '%s\n' \
        'deb https://mirrors.aliyun.com/ubuntu/ jammy main universe' \
        'deb https://mirrors.aliyun.com/ubuntu/ jammy-updates main universe' \
        'deb https://mirrors.aliyun.com/ubuntu/ jammy-security main universe' \
        > /etc/apt/sources.list''',
        "apt_install_attempts": 4,
        "system_packages": ("curl", "gcc", "g++", "libx11-dev", "make", "unzip", "xmlstarlet"),
        "shallow_checkout": True,
        "environment_setup": r'''RUN curl -fsSL --retry 3 --retry-all-errors --connect-timeout 30 \
    https://archive.apache.org/dist/ant/binaries/apache-ant-1.10.12-bin.tar.gz \
    -o /tmp/ant.tar.gz \
    && echo '4b3b557279bae4fb80210a5679180fdae3498b44cfd13368e3386e2a21dd853b  /tmp/ant.tar.gz' | sha256sum -c - \
    && tar -xzf /tmp/ant.tar.gz -C /opt \
    && rm -rf /tmp/ant.tar.gz /opt/apache-ant-1.10.12/manual
ENV ANT_HOME=/opt/apache-ant-1.10.12 JAVA_HOME=/opt/java/openjdk LANG=C.UTF-8 LC_ALL=C.UTF-8
ENV PATH="${ANT_HOME}/bin:${JAVA_HOME}/bin:${PATH}"''',
        "project_setup": (LWJGL_FIXTURES / "068" / "setup-image.sh").read_text(encoding="utf-8").rstrip(),
        "testng_suite_options": {
            "suite_name": "LWJGL OpenVR evaluation",
            "test_name": "Nullable game poses and native regressions",
            "dtd_url": "http://testng.org/testng-1.0.dtd",
        },
        "runtime_settings": (
            (LWJGL_FIXTURES / "068" / "runtime-settings.Dockerfile").read_text(encoding="utf-8").rstrip()
            + "\n\nCOPY <<'TESTNG_FORMATTER' /opt/clb/format-testng-results.sh\n"
            + (LWJGL_FIXTURES / "format-testng-results.sh").read_text(encoding="utf-8").rstrip()
            + '\nif grep -Eq "^(FAILED|SKIPPED) " <<< "$results"; then exit 1; fi\nTESTNG_FORMATTER'
        ),
    },
    "lwjgl__lwjgl3-496": {
        "base_image": "mirror.gcr.io/library/ubuntu:22.04@sha256:5ec03bb3441e8b0bf3b4f9cd4629a1ae763010dc3035bb8da3ae6cf026486401",
        "shallow_checkout": True,
        "apt_setup": r'''RUN printf '%s\n' \
    'Acquire::Retries "5";' \
    'APT::Install-Recommends "false";' \
    > /etc/apt/apt.conf.d/99-clb-downloads \
    && apt-get update -o APT::Update::Error-Mode=any \
    && apt-get install -y ca-certificates \
    && sed -i 's|http://|https://|g' /etc/apt/sources.list''',
        "apt_install_attempts": 4,
        "system_packages": (
            "ant", "curl", "gcc", "g++", "libclang-14-dev", "libffi-dev", "libx11-dev",
            "make", "openjdk-11-jdk-headless", "unzip", "xmlstarlet",
        ),
        "environment_setup": "ENV JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64 LANG=C.UTF-8 LC_ALL=C.UTF-8",
        "project_setup": (LWJGL_FIXTURES / "062" / "setup-image.sh").read_text(encoding="utf-8").rstrip(),
        "testng_suite_options": {
            "suite_name": "LWJGL LLVM evaluation",
            "test_name": "Clang CXString and native regressions",
            "dtd_url": "http://testng.org/testng-1.0.dtd",
        },
        "runtime_settings": (
            (LWJGL_FIXTURES / "062" / "runtime-settings.Dockerfile").read_text(encoding="utf-8").rstrip()
            + "\n\nCOPY <<'TESTNG_FORMATTER' /opt/clb/format-testng-results.sh\n"
            + (LWJGL_FIXTURES / "format-testng-results.sh").read_text(encoding="utf-8").rstrip()
            + '\nif grep -Eq "^(FAILED|SKIPPED) " <<< "$results"; then exit 1; fi\nTESTNG_FORMATTER'
        ),
    },
    "lwjgl__lwjgl3-673": {
        "base_image": "mirror.gcr.io/library/ubuntu:22.04@sha256:5ec03bb3441e8b0bf3b4f9cd4629a1ae763010dc3035bb8da3ae6cf026486401",
        "shallow_checkout": True,
        "apt_setup": r'''RUN printf '%s\n' \
    'Acquire::Retries "5";' \
    'APT::Install-Recommends "false";' \
    > /etc/apt/apt.conf.d/99-clb-downloads \
    && apt-get update -o APT::Update::Error-Mode=any \
    && apt-get install -y ca-certificates \
    && sed -i 's|http://|https://|g' /etc/apt/sources.list''',
        "apt_install_attempts": 4,
        "system_packages": (
            "ant", "curl", "gcc", "g++", "libffi-dev=3.4.2-4", "libx11-dev",
            "make", "openjdk-17-jdk-headless", "unzip", "xmlstarlet",
        ),
        "environment_setup": (
            "ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64 LANG=C.UTF-8 LC_ALL=C.UTF-8"
        ),
        "project_setup": r'''mkdir -p bin/libs/java /opt/clb
# The Ant build expects these Base-declared dependencies in bin/libs.
while read -r checksum name artifact; do
    curl -fsSL --retry 3 --retry-all-errors --connect-timeout 30 \
        -o "bin/libs/java/${name}" "https://repo.maven.apache.org/maven2/${artifact}"
    printf '%s  %s\n' "$checksum" "bin/libs/java/${name}" | sha256sum -c -
done <<'MAVEN_ARTIFACTS'
766ad2a0783f2687962c8ad74ceecc38a28b9f72a2d085ee438b7813e928d0c7 jsr305.jar com/google/code/findbugs/jsr305/3.0.2/jsr305-3.0.2.jar
1c9e85e272d0708c6a591dc74828c71603053b48cc75ae83cce56912a2aa063b jsr305-sources.jar com/google/code/findbugs/jsr305/3.0.2/jsr305-3.0.2-sources.jar
f28e9e881f5dcf2d197c447778369e3b2dc1a09742402577e87da58df21b86c0 testng.jar org/testng/testng/7.4.0/testng-7.4.0.jar
7cbff3a284c29a6d983aa4e4336d3a33e2e97f1aad2f78b0176c10d36ef220ec testng-sources.jar org/testng/testng/7.4.0/testng-7.4.0-sources.jar
7891debb84b5f83e9bd57593ebece3399abbe0fd938cf306b3534c57913b9615 jcommander.jar com/beust/jcommander/1.78/jcommander-1.78.jar
83168112220ac912a3dba0eebae90a4da5bf1e24b1bafd401e3d4f9f598bb2cb jquery.jar org/webjars/jquery/3.5.1/jquery-3.5.1.jar
f7b444565912ed322072c87b1a81125d826f3e0b35a07160d6994955fe1d52b6 joml.jar org/joml/joml/1.10.1/joml-1.10.1.jar
fb733853b36c90b52be2d06aa14899b16095bc5268a35a5c8948791baf742a96 joml-sources.jar org/joml/joml/1.10.1/joml-1.10.1-sources.jar
b1944c6c9b476abdd5756e04cff8b576c6a11728133d2bc54738ba785d9c8743 jmh-core.jar org/openjdk/jmh/jmh-core/1.33/jmh-core-1.33.jar
fc73b0f371cf4896a0e21636a32cffeacd7e422d417e781a0c2d9f62a7275988 jmh-core-sources.jar org/openjdk/jmh/jmh-core/1.33/jmh-core-1.33-sources.jar
19948b4b281c66d9f31217d347f1a7b77b471ebcb67d2c3fc49c914de5906c16 jmh-generator-annprocess.jar org/openjdk/jmh/jmh-generator-annprocess/1.33/jmh-generator-annprocess-1.33.jar
df26cc58f235f477db07f753ba5a3ab243ebe5789d9f89ecf68dd62ea9a66c28 jopt-simple.jar net/sf/jopt-simple/jopt-simple/5.0.4/jopt-simple-5.0.4.jar
1e56d7b058d28b65abd256b8458e3885b674c1d588fa43cd7d1cbb9c7ef2b308 commons-math3.jar org/apache/commons/commons-math3/3.6.1/commons-math3-3.6.1.jar
MAVEN_ARTIFACTS

# Ant includes bin/libs/native on the TestNG classpath. Supply its default HTML reporter resource there.
unzip -q bin/libs/java/jquery.jar 'META-INF/resources/webjars/jquery/3.5.1/jquery.min.js' -d bin/libs/native

curl -fsSL --retry 3 --retry-all-errors --connect-timeout 30 -o /tmp/kotlin-compiler.zip \
    https://github.com/JetBrains/kotlin/releases/download/v1.5.21/kotlin-compiler-1.5.21.zip
echo 'f3313afdd6abf1b8c75c6292f4e41f2dbafefc8f6c72762c7ba9b3daeef5da59  /tmp/kotlin-compiler.zip' | sha256sum -c -
unzip -q /tmp/kotlin-compiler.zip -d bin/libs
rm /tmp/kotlin-compiler.zip
test "$(cat bin/libs/kotlinc/build.txt)" = "1.5.21-release-314"
chmod +x bin/libs/kotlinc/bin/*

echo 'fe417849a4af3c711b6b94f45219fbeb788896aaab478dd1806ecc23a8cfb85e  /usr/lib/x86_64-linux-gnu/libffi_pic.a' | sha256sum -c -
install -D -m 0644 /usr/lib/x86_64-linux-gnu/libffi_pic.a bin/libs/native/linux/x64/org/lwjgl/libffi.a

# The stock compile-tests target also compiles JMH benchmarks and demos that use these bindings.
{
    printf '%s\n' 'build.type=release/3.3.0' 'build.offline=true'
    xmlstarlet sel -t -m '//*[starts-with(@name, "binding.")]/@name | //*[starts-with(@property, "binding.")]/@property' \
        -v . -n config/build-bindings.xml |
        sort -u |
        awk '/^binding\.(glfw|jemalloc|libdivide|openal|opengl|rpmalloc|stb|vulkan)$/ { print $0 "=true"; next }
            $0 != "binding.DISABLE_CHECKS" { print $0 "=false" }'
} > /opt/clb/lwjgl-vulkan.properties
grep -qx 'binding.vulkan=true' /opt/clb/lwjgl-vulkan.properties''',
        "runtime_settings": (
            """COPY <<'TESTNG_SUITE' /opt/clb/lwjgl-config/tests.xml
@TESTNG_SUITE@
TESTNG_SUITE

RUN ln -s /testbed/config/build-assets.xml /testbed/config/build-bindings.xml \\
    /testbed/config/build-definitions.xml /testbed/config/linux /opt/clb/lwjgl-config/ \\
    && printf '%s\\n' \\
        'config=/opt/clb/lwjgl-config' \\
        'gcc.version=11' \\
        'jvmargs=-Dorg.lwjgl.librarypath=/testbed/bin/libs/native/linux/x64/org/lwjgl -Dorg.lwjgl.vulkan.explicitInit=true' \\
        >> /opt/clb/lwjgl-vulkan.properties

COPY <<'TESTNG_FORMATTER' /opt/clb/format-testng-results.sh
"""
            + (LWJGL_FIXTURES / "format-testng-results.sh").read_text(encoding="utf-8").rstrip()
            + "\nTESTNG_FORMATTER"
        ),
    },
    "lwjgl__lwjgl3-115": {
        "base_image": "mirror.gcr.io/library/eclipse-temurin:8-jdk-jammy@sha256:d57e5d0e3e5dd4cabb74feccfdb36249a58c76a3354a33ee8737813df93b7e0d",
        "apt_setup": r'''RUN printf '%s\n' \
    'Acquire::Retries "5";' \
    'Acquire::Languages "none";' \
    'APT::Install-Recommends "false";' \
    > /etc/apt/apt.conf.d/99-clb-downloads \
    && printf '%s\n' \
        'deb https://mirrors.aliyun.com/ubuntu/ jammy main universe' \
        'deb https://mirrors.aliyun.com/ubuntu/ jammy-updates main universe' \
        'deb https://mirrors.aliyun.com/ubuntu/ jammy-security main universe' \
        > /etc/apt/sources.list''',
        "apt_install_attempts": 4,
        "system_packages": ("curl", "gcc", "libc6-dev", "libffi-dev", "libx11-dev", "unzip", "xmlstarlet"),
        "shallow_checkout": True,
        "environment_setup": r'''RUN curl -fsSL --retry 3 --retry-all-errors --connect-timeout 30 \
    https://archive.apache.org/dist/ant/binaries/apache-ant-1.10.12-bin.tar.gz \
    -o /tmp/ant.tar.gz \
    && echo '4b3b557279bae4fb80210a5679180fdae3498b44cfd13368e3386e2a21dd853b  /tmp/ant.tar.gz' | sha256sum -c - \
    && tar -xzf /tmp/ant.tar.gz -C /opt \
    && rm -rf /tmp/ant.tar.gz /opt/apache-ant-1.10.12/manual
ENV ANT_HOME=/opt/apache-ant-1.10.12 JAVA_HOME=/opt/java/openjdk LANG=C.UTF-8 LC_ALL=C.UTF-8
ENV PATH="${ANT_HOME}/bin:${JAVA_HOME}/bin:${PATH}"''',
        "project_setup": (LWJGL_FIXTURES / "074" / "setup-image.sh").read_text(encoding="utf-8").rstrip(),
        "testng_suite_options": {
            "suite_name": "LWJGL Pointer initialization evaluation",
            "test_name": "Initialization regression and existing core tests",
            "dtd_url": "http://testng.org/testng-1.0.dtd",
        },
        "runtime_settings": (
            (LWJGL_FIXTURES / "074" / "runtime-settings.Dockerfile").read_text(encoding="utf-8").rstrip()
            + "\n\nCOPY <<'TESTNG_FORMATTER' /opt/clb/format-testng-results.sh\n"
            + (LWJGL_FIXTURES / "format-testng-results.sh").read_text(encoding="utf-8").rstrip()
            + '\nif grep -Eq "^(FAILED|SKIPPED) " <<< "$results"; then exit 1; fi\nTESTNG_FORMATTER'
        ),
    },
    "lwjgl__lwjgl3-87": {
        "base_image": "mirror.gcr.io/library/eclipse-temurin:8-jdk-jammy@sha256:d57e5d0e3e5dd4cabb74feccfdb36249a58c76a3354a33ee8737813df93b7e0d",
        "apt_setup": r'''RUN printf '%s\n' \
    'Acquire::Retries "5";' \
    'Acquire::Languages "none";' \
    'APT::Install-Recommends "false";' \
    > /etc/apt/apt.conf.d/99-clb-downloads \
    && printf '%s\n' \
        'deb https://mirrors.aliyun.com/ubuntu/ jammy main universe' \
        'deb https://mirrors.aliyun.com/ubuntu/ jammy-updates main universe' \
        'deb https://mirrors.aliyun.com/ubuntu/ jammy-security main universe' \
        > /etc/apt/sources.list''',
        "apt_install_attempts": 4,
        "system_packages": ("curl", "gcc", "libc6-dev", "libffi-dev", "libx11-dev", "unzip", "xmlstarlet"),
        "shallow_checkout": True,
        "environment_setup": r'''RUN curl -fsSL --retry 3 --retry-all-errors --connect-timeout 30 \
    https://archive.apache.org/dist/ant/binaries/apache-ant-1.10.12-bin.tar.gz \
    -o /tmp/ant.tar.gz \
    && echo '4b3b557279bae4fb80210a5679180fdae3498b44cfd13368e3386e2a21dd853b  /tmp/ant.tar.gz' | sha256sum -c - \
    && tar -xzf /tmp/ant.tar.gz -C /opt \
    && rm -rf /tmp/ant.tar.gz /opt/apache-ant-1.10.12/manual
ENV ANT_HOME=/opt/apache-ant-1.10.12 JAVA_HOME=/opt/java/openjdk LANG=C.UTF-8 LC_ALL=C.UTF-8
ENV PATH="${ANT_HOME}/bin:${JAVA_HOME}/bin:${PATH}"''',
        "project_setup": (LWJGL_FIXTURES / "075" / "setup-image.sh").read_text(encoding="utf-8").rstrip(),
        "testng_suite_options": {
            "suite_name": "LWJGL DebugAllocator evaluation",
            "test_name": "Null-pointer frees and existing core tests",
            "dtd_url": "http://testng.org/testng-1.0.dtd",
        },
        "runtime_settings": (
            (LWJGL_FIXTURES / "075" / "runtime-settings.Dockerfile").read_text(encoding="utf-8").rstrip()
            + "\n\nCOPY <<'TESTNG_FORMATTER' /opt/clb/format-testng-results.sh\n"
            + (LWJGL_FIXTURES / "format-testng-results.sh").read_text(encoding="utf-8").rstrip()
            + '\nif grep -Eq "^(FAILED|SKIPPED) " <<< "$results"; then exit 1; fi\nTESTNG_FORMATTER'
        ),
    },
    "lwjgl__lwjgl3-409": {
        "base_image": "docker.io/library/eclipse-temurin:8-jdk-jammy@sha256:d57e5d0e3e5dd4cabb74feccfdb36249a58c76a3354a33ee8737813df93b7e0d",
        "shallow_checkout": True,
        "apt_setup": JEP_APT_SETUP,
        "apt_install_attempts": 4,
        "system_packages": (
            "ant", "file", "g++", "gcc", "libx11-dev", "make", "python3",
            "python-is-python3", "unzip", "xz-utils",
        ),
        "environment_setup": "ENV JAVA_HOME=/opt/java/openjdk LANG=C.UTF-8 LC_ALL=C.UTF-8",
        "project_setup": r"""# Resolve dependencies for the historical Ant build before compiling native code.
sed -i 's#http://central.maven.org/maven2#https://repo1.maven.org/maven2#g' config/build-definitions.xml
C_INCLUDE_PATH=/testbed/modules/lwjgl/core/src/main/c/dyncall ant -Dbuild.type=release/3.2.1 -Dbuild.offline=false \
    -Dbinding.assimp=false -Dbinding.bgfx=false -Dbinding.egl=false \
    -Dbinding.glfw=false -Dbinding.jawt=false -Dbinding.jemalloc=false \
    -Dbinding.lmdb=false -Dbinding.lz4=false -Dbinding.nanovg=false \
    -Dbinding.nfd=false -Dbinding.nuklear=false -Dbinding.odbc=false \
    -Dbinding.openal=false -Dbinding.opencl=false -Dbinding.opengl=false \
    -Dbinding.opengles=false -Dbinding.openvr=false -Dbinding.par=false \
    -Dbinding.remotery=false -Dbinding.rpmalloc=false -Dbinding.sse=false \
    -Dbinding.stb=false -Dbinding.tinyexr=false -Dbinding.tinyfd=false \
    -Dbinding.tootle=false -Dbinding.vma=false -Dbinding.vulkan=false \
    -Dbinding.xxhash=false -Dbinding.yoga=false -Dbinding.zstd=false \
    compile-templates compile-native
mkdir -p bin/classes/test
javac -cp "bin/classes/lwjgl/core:bin/libs/java/jsr305.jar:bin/libs/java/testng.jar" \
    -d bin/classes/test modules/lwjgl/core/src/test/java/org/lwjgl/system/MemoryUtilTest.java
git checkout -- modules/lwjgl/core/src/generated config/build-definitions.xml""",
        "runtime_settings": r'''LABEL benchmark.instance_id="${INSTANCE_ID}" benchmark.base_commit="${BASE_COMMIT}" \
      org.opencontainers.image.source="https://github.com/LWJGL/lwjgl3"''',
    },
    "mdsplus__mdsplus-1423": {
        "base_image": "docker.io/library/ubuntu:20.04@sha256:8feb4d8ca5354def3d8fce243717141ce31e2c428701f6682bd2fafe15388214",
        "branch": "alpha_release-7-54-3",
        "apt_install_attempts": 4,
        "apt_setup": MDSPLUS_APT_SETUP,
        "system_packages": (
            "autoconf", "automake", "bison", "build-essential", "flex", "gfortran", "liblzma-dev",
            "libreadline-dev", "libtool", "libxml2-dev", "openjdk-11-jdk-headless", "pkg-config",
            "python3", "python-is-python3",
        ),
        "environment_setup": "ENV LANG=C.UTF-8 LC_ALL=C.UTF-8",
        "project_setup": r'''mkdir -p /build /benchmark /inputs /results
(
    cd /build
    NOF77=yes /testbed/configure --prefix=/usr/local/mdsplus --disable-java --without-x
    make
    make install
)
make -C /build/tditest/testing check TESTS=test-tdishr.tdi
git clean -fdx''',
    },
    "mdsplus__mdsplus-2379": {
        "base_image": "docker.io/library/ubuntu:20.04@sha256:8feb4d8ca5354def3d8fce243717141ce31e2c428701f6682bd2fafe15388214",
        "branch": "alpha_release-7-134-6",
        "apt_install_attempts": 4,
        "apt_setup": MDSPLUS_APT_SETUP,
        "system_packages": (
            "autoconf", "automake", "bison", "build-essential", "flex", "gfortran", "gperf",
            "liblzma-dev", "libmotif-dev", "libreadline-dev", "libtool", "libxml2-dev", "libx11-dev",
            "libxext-dev", "libxinerama-dev", "libxmu-dev", "libxpm-dev", "libxt-dev",
            "openjdk-11-jdk-headless", "pkg-config", "python3", "python-is-python3",
        ),
        "environment_setup": "ENV LANG=C.UTF-8 LC_ALL=C.UTF-8",
        "project_setup": r'''mkdir -p /build /inputs /results
./bootstrap
(
    cd /build
    NOF77=yes /testbed/configure --prefix=/usr/local/mdsplus --disable-java
    make
    make install
)

# The upstream TreeShr expected output assumes an owner UID of 64.
groupadd --gid 64 benchmark
useradd --uid 64 --gid 64 --create-home --shell /bin/bash benchmark
git config --system --add safe.directory /testbed
chown -R benchmark:benchmark /testbed /build /usr/local/mdsplus /inputs /results
runuser -u benchmark -- env HOME=/home/benchmark \
    PATH="/build/bin:/usr/local/mdsplus/bin:$PATH" LD_LIBRARY_PATH=/build/lib \
    make -C /build/tditest/testing check TESTS='test-tdishr.tdi test-treeshr.tdi'
runuser -u benchmark -- git reset --hard "$BASE_COMMIT"
runuser -u benchmark -- git clean -fdx''',
    },
}
MULTILINGUAL_STYLE_TESTS = {
    "ninia__jep-79",
    "kohlschutter__junixsocket-116",
    "kohlschutter__junixsocket-135",
    "kohlschutter__junixsocket-140",
    "kohlschutter__junixsocket-81",
    "kohlschutter__junixsocket-97",
    "kohlschutter__junixsocket-case160-90",
    "kohlschutter__junixsocket-case161-90",
    "lwjgl__lwjgl3-115",
    "lwjgl__lwjgl3-409",
    "lwjgl__lwjgl3-418",
    "lwjgl__lwjgl3-496",
    "lwjgl__lwjgl3-673",
    "lwjgl__lwjgl3-87",
    "mdsplus__mdsplus-1423",
    "mdsplus__mdsplus-2379",
    "ninia__jep-17",
    "ninia__jep-22",
    "ninia__jep-40",
    "ninia__jep-77",
    "ninia__jep-9",
    "uclouvain__openjpeg-579",
}
GUARDED_MULTILINGUAL_SETUP = MULTILINGUAL_STYLE_TESTS - {"kohlschutter__junixsocket-116"}
PILOT_NORMALIZERS = {
}


EVAL_SETUP = {}


DIRECT_TEST_BUILDS = {
    "lwjgl__lwjgl3-409": r"""(C_INCLUDE_PATH=/testbed/modules/lwjgl/core/src/main/c/dyncall \
    ant -Dbuild.offline=true \
        -Dbinding.assimp=false -Dbinding.bgfx=false -Dbinding.egl=false \
        -Dbinding.glfw=false -Dbinding.jawt=false -Dbinding.jemalloc=false \
        -Dbinding.lmdb=false -Dbinding.lz4=false -Dbinding.nanovg=false \
        -Dbinding.nfd=false -Dbinding.nuklear=false -Dbinding.odbc=false \
        -Dbinding.openal=false -Dbinding.opencl=false -Dbinding.opengl=false \
        -Dbinding.opengles=false -Dbinding.openvr=false -Dbinding.par=false \
        -Dbinding.remotery=false -Dbinding.rpmalloc=false -Dbinding.sse=false \
        -Dbinding.stb=false -Dbinding.tinyexr=false -Dbinding.tinyfd=false \
        -Dbinding.tootle=false -Dbinding.vma=false -Dbinding.vulkan=false \
        -Dbinding.xxhash=false -Dbinding.yoga=false -Dbinding.zstd=false \
        compile-templates compile && \
    mkdir -p bin/classes/test && \
    javac -cp "bin/classes/lwjgl/core:bin/libs/java/jsr305.jar:bin/libs/java/testng.jar" \
        -d bin/classes/test \
        modules/lwjgl/core/src/test/java/org/lwjgl/system/MemoryUtilTest.java)""",
    "ninia__jep-79": (files(__package__) / "fixtures/ninia__jep/093/prepare-tests.sh").read_text(encoding="utf-8").rstrip(),
    "uclouvain__openjpeg-579": 'cmake --build /opt/openjpeg-build --parallel "$(nproc)"',
    "kohlschutter__junixsocket-81": f"mvn -B -o -ntp -Dstyle.color=never {JUNIXSOCKET_81_BUILD_OPTIONS}",
    "mdsplus__mdsplus-1423": "make -C /build && make -C /build install",
    "mdsplus__mdsplus-2379": "./bootstrap && make -C /build",
    "ninia__jep-17": (
        "python setup.py install &&\n"
        "sed -i \"s/unittest.main(module='tests')/unittest.main(module='tests', verbosity=2)/\" runtests.py"
    ),
    "ninia__jep-22": (
        "python setup.py install &&\n"
        "sed -i \"s/unittest.main(module='tests')/unittest.main(module='tests', verbosity=2)/\" runtests.py"
    ),
    "ninia__jep-40": "python setup.py install",
    "ninia__jep-77": "sed -i 's/unittest.TextTestRunner()/unittest.TextTestRunner(verbosity=2)/' tests/runtests.py",
    "ninia__jep-9": "python setup.py install &&\n"
    "sed -i \"s/unittest.main(module='tests')/unittest.main(module='tests', verbosity=2)/\" runtests.py",
    "kohlschutter__junixsocket-140": f"mvn -B -o -ntp -Dstyle.color=never {JUNIXSOCKET_140_BUILD_OPTIONS}",
    "kohlschutter__junixsocket-116": r"""mvn -B -o -Puse-snapshots,release-native \
        -pl junixsocket-native-custom -am clean install \
        -DskipTests \
        -Djunixsocket.custom.arch=amd64-Linux-clang-jni \
        -Djunixsocket.custom.shaded=default""",
    "kohlschutter__junixsocket-135": r"""mvn -B -o -Prelease-native \
        -pl junixsocket-native-custom,junixsocket-jetty -am clean install \
        -DskipTests \
        -Djunixsocket.custom.arch=amd64-Linux-clang-jni \
        -Djunixsocket.custom.shaded=default""",
    "kohlschutter__junixsocket-97": r"""(
    mvn -B -o -Prelease-native \
        -pl junixsocket-native-common,junixsocket-native-custom -am clean install \
        -Dmaven.test.skip=true \
        -Djunixsocket.custom.arch=amd64-Linux-clang-jni \
        -Djunixsocket.custom.shaded=default \
        && mvn -B -o -f junixsocket-common/pom.xml package -Dmaven.test.skip=true
)""",
    "kohlschutter__junixsocket-case160-90": r"""mvn -B -o -Prelease-native \
        -pl junixsocket-native-common,junixsocket-native-custom -am clean install \
        -Dmaven.test.skip=true \
        -Djunixsocket.custom.arch=amd64-Linux-clang-jni \
        -Djunixsocket.custom.shaded=default""",
    "kohlschutter__junixsocket-case161-90": r"""mvn -B -o -Prelease-native \
        -pl junixsocket-native-common,junixsocket-native-custom -am clean install \
        -Dmaven.test.skip=true \
        '-Djunixsocket.native.clang.c.options=-Wall -Wextra -Wno-reserved-id-macro -Wno-undef -Wno-cast-qual -Wno-disabled-macro-expansion -Wno-language-extension-token -Wno-gnu-auto-type -Wno-c++11-extensions -Wno-c++98-compat -Wno-empty-translation-unit -Wno-gnu-empty-initializer -Werror-implicit-function-declaration -Wint-conversion -Wno-unused-command-line-argument -fno-strict-overflow -finline-functions -fwrapv -fPIC -fvisibility=hidden -fno-common -Os -std=gnu11 -Djunixsocket_use_poll_for_read' \
        -Djunixsocket.custom.arch=amd64-Linux-clang-jni \
        -Djunixsocket.custom.shaded=default""",
}

DIRECT_TEST_COMMANDS = {
    "lwjgl__lwjgl3-409": r"""java -ea -Dorg.lwjgl.util.Debug=true -Dorg.lwjgl.util.DebugAllocator=true \
    -Djava.library.path="bin/libs:bin/libs/linux/x64" \
    -cp "bin/classes/lwjgl/core:bin/classes/test:bin/libs/java/testng.jar:bin/libs/java/jcommander.jar" \
    org.testng.TestNG -verbose 2 -testclass org.lwjgl.system.MemoryUtilTest 2>&1 \
    | sed -E 's/^(PASSED|FAILED|SKIPPED): ([A-Za-z0-9_]+).*/\1 org.lwjgl.system.MemoryUtilTest.\2/'""",
    "ninia__jep-79": "python -m unittest -v tests.test_pyembed_version 2>&1",
    "lwjgl__lwjgl3-418": r"""
    rm -f -- bin/test/testng-results.xml || exit 2
    ant -noinput -propertyfile /opt/clb/lwjgl-openvr.properties all || exit 2
    bash /opt/clb/format-testng-results.sh bin/test/testng-results.xml /opt/clb/lwjgl-config/tests.xml
""",
    "lwjgl__lwjgl3-496": r"""
    rm -f -- bin/test/testng-results.xml || exit 2
    ant -noinput -propertyfile /opt/clb/lwjgl-llvm.properties all || exit 2
    bash /opt/clb/format-testng-results.sh bin/test/testng-results.xml /opt/clb/lwjgl-config/tests.xml
""",
    "uclouvain__openjpeg-579": r"""ctest --test-dir /opt/openjpeg-build --output-on-failure \
    -R '^NR-ENC-issue571[.]tif-[0-9]+-(encode|lossless-decode|lossless-compare)$' 2>&1 \
    | sed -E 's@^[[:space:]]*[0-9]+/[0-9]+ Test +#[0-9]+: ([^ ]+) +[.* ]+(Passed|Failed) .*@\U\2\E \1@'""",
    "lwjgl__lwjgl3-673": r"""
    rm -f -- bin/test/testng-results.xml || exit 2
    ant_status=0
    ant -noinput -propertyfile /opt/clb/lwjgl-vulkan.properties all || ant_status=$?
    bash /opt/clb/format-testng-results.sh bin/test/testng-results.xml /opt/clb/lwjgl-config/tests.xml || exit 2
    exit "$ant_status"
""",
    "kohlschutter__junixsocket-81": "\n@MAVEN_TEST_COMMANDS@\n",
    "mdsplus__mdsplus-1423": "make -C /build/tditest/testing check TESTS=test-tdishr.tdi && make -C /build/tditest/testing check TESTS=test-treeshr.tdi",
    "mdsplus__mdsplus-2379": "make -C /build/tditest/testing check TESTS='test-tdishr.tdi test-treeshr.tdi'",
    "ninia__jep-17": "python setup.py test 2>&1",
    "ninia__jep-22": "python setup.py test 2>&1",
    "ninia__jep-40": "python setup.py test 2>&1",
    "ninia__jep-77": "python setup.py test 2>&1",
    "ninia__jep-9": "python setup.py test 2>&1",
    "lwjgl__lwjgl3-87": r"""
    rm -f -- bin/HTML/tests/testng-results.xml || exit 2
    ant -noinput -propertyfile /opt/clb/lwjgl-debug-allocator.properties all || exit 2
    bash /opt/clb/format-testng-results.sh bin/HTML/tests/testng-results.xml /opt/clb/lwjgl-config/tests.xml
""",
    "lwjgl__lwjgl3-115": r"""
    rm -f -- bin/HTML/tests/testng-results.xml || exit 2
    ant -noinput -propertyfile /opt/clb/lwjgl-pointer.properties all || exit 2
    bash /opt/clb/format-testng-results.sh bin/HTML/tests/testng-results.xml /opt/clb/lwjgl-config/tests.xml
""",
    "kohlschutter__junixsocket-140": "\n@MAVEN_TEST_COMMANDS@\n",
    "kohlschutter__junixsocket-116": r'''mvn -B -o -Dstyle.color=never -Puse-snapshots -pl junixsocket-common -am test \
    -Dtest=org.newsclub.net.unix.AFUNIXSocketAddressTest#testAbstractNamespace && \
mvn -B -o -Dstyle.color=never -Puse-snapshots -pl junixsocket-common -am test \
    -Dtest=org.newsclub.net.unix.domain.AbstractNamespaceTest#testBind && \
mvn -B -o -Dstyle.color=never -Puse-snapshots -pl junixsocket-common -am test \
    -Dtest=org.newsclub.net.unix.domain.AbstractNamespaceTest#testBindTrailingZeroes''',
    "kohlschutter__junixsocket-135": r'''mvn -B -o -Dstyle.color=never -f junixsocket-jetty/pom.xml test \
    -Dtest=org.eclipse.jetty.unixdomain.server.UnixDomainTest#testHTTPOverUnixDomain && \
mvn -B -o -Dstyle.color=never -f junixsocket-jetty/pom.xml test -Dsurefire.timeout=30 \
    -Dtest=org.eclipse.jetty.unixdomain.server.UnixDomainTest#testLargeBody''',
    "kohlschutter__junixsocket-97": r"""
    common_jar="$(find junixsocket-common/target -maxdepth 1 -type f \
        -name 'junixsocket-common-*.jar' ! -name '*-sources.jar' \
        ! -name '*-javadoc.jar' ! -name '*-tests.jar' -print -quit)"
    native_common_jar="$(find junixsocket-native-common/target -maxdepth 1 -type f \
        -name 'junixsocket-native-common-*.jar' ! -name '*-sources.jar' \
        ! -name '*-javadoc.jar' -print -quit)"
    native_custom_jar="$(find junixsocket-native-custom/target -maxdepth 1 -type f \
        -name '*default.jar' -print -quit)"
    [[ -n "$common_jar" && -n "$native_common_jar" && -n "$native_custom_jar" ]] || exit 2
    class_path="$common_jar:$native_common_jar:$native_custom_jar"

    mkdir -p benchmark-tests/target/classes || exit 2
    javac -cp "$class_path" -d benchmark-tests/target/classes \
        benchmark-tests/src/test/java/org/newsclub/net/unix/{FileDescriptorCastRegressionTest,StdinSocketApp}.java \
        || exit 2
    java -cp "$class_path:benchmark-tests/target/classes" \
        org.newsclub.net.unix.FileDescriptorCastRegressionTest 2>&1 \
        | sed -E \
            -e 's/^([^ ]+) \(([^)]+)\) \.\.\. ok$/PASSED \2.\1/' \
            -e 's/^([^ ]+) \(([^)]+)\) \.\.\. ERROR$/ERROR \2.\1/'
""",
    "kohlschutter__junixsocket-case160-90": r"""mvn -B -o -Dstyle.color=never -f junixsocket-common/pom.xml test \
    -Dtest=org.newsclub.net.unix.SoTimeoutTest#testSocketTimeoutExceptionRead && \
mvn -B -o -Dstyle.color=never -f junixsocket-common/pom.xml test \
    -Dsurefire.timeout=15 -Dtest=org.newsclub.net.unix.SoTimeoutTest#testSocketTimeoutExceptionWrite""",
    "kohlschutter__junixsocket-case161-90": r"""mvn -B -o -Dstyle.color=never -f junixsocket-common/pom.xml test \
    -Dtest=org.newsclub.net.unix.SoTimeoutTest#issue14Pass && \
mvn -B -o -Dstyle.color=never -f junixsocket-common/pom.xml test \
    -Dsurefire.timeout=30 -Dtest=org.newsclub.net.unix.SoTimeoutTest#testSocketTimeoutException""",
}

DIRECT_TEST_FIXTURES = {}
DIRECT_TEST_TRACKED_FILES = {

    "lwjgl__lwjgl3-87": {
        "modules/core/src/test/java/org/lwjgl/system/MemoryUtilTest.java",
        "modules/core/src/test/java/org/lwjgl/system/APIBufferTest.java",
    },
    "lwjgl__lwjgl3-115": {
        "modules/core/src/test/java/org/lwjgl/system/MemoryUtilTest.java",
        "modules/core/src/test/java/org/lwjgl/system/APIBufferTest.java",
    },
    "lwjgl__lwjgl3-418": {
        "modules/lwjgl/core/src/test/java/org/lwjgl/system/MemoryUtilTest.java",
        "modules/lwjgl/core/src/test/java/org/lwjgl/system/dyncall/DynCallTest.java",
    },
    "lwjgl__lwjgl3-496": {
        "modules/lwjgl/core/src/test/java/org/lwjgl/system/MemoryUtilTest.java",
        "modules/lwjgl/core/src/test/java/org/lwjgl/system/dyncall/DynCallTest.java",
    },
    "kohlschutter__junixsocket-140": {
        "junixsocket-common/src/test/java/org/newsclub/net/unix/domain/SocketAddressTest.java",
    },
    "lwjgl__lwjgl3-673": {
        "modules/lwjgl/vulkan/src/test/java/org/lwjgl/vulkan/VulkanTest.java",
    },
    "ninia__jep-17": {"runtests.py"},
    "ninia__jep-22": {"runtests.py"},
    "ninia__jep-77": {"tests/runtests.py"},
    "ninia__jep-9": {"runtests.py"},
}


# Default build commands for each upstream project.
BUILD_BY_PROJECT = {
    "kohlschutter__junixsocket": r"""build_project() {
    python3 /benchmark/build_project.py
}
""",
    "lwjgl__lwjgl3": r"""build_project() {
    command -v python3 >/dev/null && command -v git >/dev/null \
        && command -v gcc >/dev/null && command -v java >/dev/null \
        && command -v javac >/dev/null || return 2
    python3 /benchmark/build_project.py /testbed
}
""",
    "mdsplus__mdsplus": r"""
build_project() {
    make -C /build
    make -C /build install
}

run_one_tdi_test() {
    local test_name="$1"
    local status
    local test_dir=/build/tditest/testing

    rm -f "${test_dir}/${test_name}.log" "${test_dir}/${test_name}.trs" "${test_dir}/test-suite.log"
    make -C "${test_dir}" check TESTS="${test_name}.tdi"
    status=$?
    if [[ "${status}" -eq 0 ]]; then
        printf '%s (MDSplus.tditest) ... ok\n' "${test_name}"
    else
        printf '%s (MDSplus.tditest) ... FAIL\n' "${test_name}"
    fi
    return "${status}"
}

""",
    "ninia__jep": r"""
# Case-specific build and test functions sourced by run_evaluation.sh.

build_project() {
    python setup.py clean >/dev/null 2>&1 || true
    python setup.py build

    CASE_NATIVE_LIB="$(find build -type f -name 'jep*.so' -print -quit)"
    [[ -n "${CASE_NATIVE_LIB}" ]] || return 10
    CASE_NATIVE_DIR="$(dirname "${CASE_NATIVE_LIB}")"
    ln -sf "$(basename "${CASE_NATIVE_LIB}")" "${CASE_NATIVE_DIR}/libjep.so"

    CASE_PROJECT_VERSION="$(python -c "ns={}; exec(open('jep/version.py').read(), ns); print(ns['VERSION'])")" \
        || return 11
    CASE_CLASSPATH="build/java/jep-${CASE_PROJECT_VERSION}.jar"
    CASE_CLASSPATH="${CASE_CLASSPATH}:build/java/jep.test-${CASE_PROJECT_VERSION}.jar"
    for CASE_JAR in tests/lib/*.jar; do
        [[ -f "${CASE_JAR}" ]] && CASE_CLASSPATH="${CASE_CLASSPATH}:${CASE_JAR}"
    done

    export LD_LIBRARY_PATH="/opt/anaconda3/lib:${CASE_NATIVE_DIR}:${LD_LIBRARY_PATH:-}"
    local python_lib
    python_lib="$(find /opt/anaconda3/lib -maxdepth 1 -type f \
        \( -name 'libpython3.5m.so*' -o -name 'libpython3.5.so*' \) \
        | head -n 1)"
    if [[ -n "${python_lib}" ]]; then
        export LD_PRELOAD="${python_lib}${LD_PRELOAD:+:${LD_PRELOAD}}"
    fi
}

""",
}


JEP_BUILD_WITH_ANNOTATIONS = r"""
# Case-specific build and test functions sourced by run_evaluation.sh.

build_project() {
    python setup.py clean >/dev/null 2>&1 || true
    python setup.py build

    CASE_NATIVE_LIB="$(find build -type f -name 'jep*.so' -print -quit)"
    [[ -n "${CASE_NATIVE_LIB}" ]] || return 10
    CASE_NATIVE_DIR="$(dirname "${CASE_NATIVE_LIB}")"
    ln -sf "$(basename "${CASE_NATIVE_LIB}")" "${CASE_NATIVE_DIR}/libjep.so"

    CASE_PROJECT_VERSION="$(python -c "ns={}; exec(open('jep/version.py').read(), ns); print(ns['VERSION'])")" \
        || return 11
    CASE_CLASSPATH="build/java/jep-${CASE_PROJECT_VERSION}.jar"
    CASE_CLASSPATH="${CASE_CLASSPATH}:build/java/jep.test-${CASE_PROJECT_VERSION}.jar"
    CASE_CLASSPATH="${CASE_CLASSPATH}:tests/lib/sqlitejdbc-v056.jar:tests/lib/fakenetty.jar"

    export LD_LIBRARY_PATH="/opt/python-3.4.10/lib:${CASE_NATIVE_DIR}:${LD_LIBRARY_PATH:-}"
    local python_lib
    python_lib="$(find /opt/python-3.4.10/lib -maxdepth 1 -type f \
        \( -name 'libpython3.4m.so*' -o -name 'libpython3.4.so*' \) \
        | head -n 1)"
    if [[ -n "${python_lib}" ]]; then
        export LD_PRELOAD="${python_lib}${LD_PRELOAD:+:${LD_PRELOAD}}"
    fi
}

"""


# Builds that differ from their project's default.
BUILD_OVERRIDES = {
    "lwjgl__lwjgl3-409": r"""
build_project() {
    local flags=(
        -Dbinding.assimp=false -Dbinding.bgfx=false -Dbinding.egl=false
        -Dbinding.glfw=false -Dbinding.jawt=false -Dbinding.jemalloc=false
        -Dbinding.lmdb=false -Dbinding.lz4=false -Dbinding.nanovg=false
        -Dbinding.nfd=false -Dbinding.nuklear=false -Dbinding.odbc=false
        -Dbinding.openal=false -Dbinding.opencl=false -Dbinding.opengl=false
        -Dbinding.opengles=false -Dbinding.openvr=false -Dbinding.par=false
        -Dbinding.remotery=false -Dbinding.rpmalloc=false -Dbinding.sse=false
        -Dbinding.stb=false -Dbinding.tinyexr=false -Dbinding.tinyfd=false
        -Dbinding.tootle=false -Dbinding.vma=false -Dbinding.vulkan=false
        -Dbinding.xxhash=false -Dbinding.yoga=false -Dbinding.zstd=false
    )
    if ! C_INCLUDE_PATH=/testbed/modules/lwjgl/core/src/main/c/dyncall \
        ant -Dbuild.offline=true "${flags[@]}" compile-templates compile; then
        return 1
    fi

    mkdir -p bin/classes/test
    javac -cp "bin/classes/lwjgl/core:bin/libs/java/jsr305.jar:bin/libs/java/testng.jar" \
        -d bin/classes/test \
        modules/lwjgl/core/src/test/java/org/lwjgl/system/MemoryUtilTest.java || return 1
}

""",
    "ninia__jep-22": JEP_BUILD_WITH_ANNOTATIONS,
    "ninia__jep-17": JEP_BUILD_WITH_ANNOTATIONS,
}


JEP_VERBOSE_TESTS = r"""    java -classpath "${CASE_CLASSPATH}" \
        -Djava.library.path="${CASE_NATIVE_DIR}" \
        jep.Run /benchmark/run_tests_verbose.py
}
"""


# Commands executed inside run_project_tests for each instance.
TEST_COMMANDS = {
    "lwjgl__lwjgl3-409": r"""    local cp="bin/classes/lwjgl/core:bin/classes/test:bin/libs/java/testng.jar:bin/libs/java/jcommander.jar"
    local native="bin/libs:bin/libs/linux/x64"
    local raw=/tmp/testng.raw.log

    java -ea -Dorg.lwjgl.util.Debug=true -Dorg.lwjgl.util.DebugAllocator=true \
        -Djava.library.path="${native}" -cp "${cp}" \
        org.testng.TestNG -verbose 2 -testclass org.lwjgl.system.MemoryUtilTest >"${raw}" 2>&1
    local status=$?
    cat "${raw}"

    # Keep the complete TestNG log while emitting stable unittest-shaped lines
    # consumed by the generic evaluator.
    if grep -q '^PASSED: testTextDecoding' "${raw}"; then
        echo 'testTextDecoding (org.lwjgl.system.MemoryUtilTest) ... ok'
    else
        echo 'testTextDecoding (org.lwjgl.system.MemoryUtilTest) ... FAIL'
    fi
    if grep -q '^PASSED: testUTF8' "${raw}"; then
        echo 'testUTF8 (org.lwjgl.system.MemoryUtilTest) ... ok'
    else
        echo 'testUTF8 (org.lwjgl.system.MemoryUtilTest) ... FAIL'
    fi
    return "${status}"
}
""",
    "mdsplus__mdsplus-1423": r"""    local control_status=0
    local target_status=0

    run_one_tdi_test test-tdishr || control_status=$?
    run_one_tdi_test test-treeshr || target_status=$?
    [[ "${control_status}" -eq 0 && "${target_status}" -eq 0 ]]
}
""",
    "ninia__jep-40": r"""    java -classpath "${CASE_CLASSPATH}" \
        -Djava.library.path="${CASE_NATIVE_DIR}" \
        jep.Run runtests.py
}
""",
    "ninia__jep-22": r"""    export BENCHMARK_CHILD_LOG_DIR=/results/children
    java -classpath "${CASE_CLASSPATH}" \
        -Djava.library.path="${CASE_NATIVE_DIR}" \
        jep.Run /benchmark/run_tests_verbose.py
}
""",
    "ninia__jep-17": JEP_VERBOSE_TESTS,
}


# Files shared by every task of a project.
PROJECT_FIXTURES = {
    "mdsplus__mdsplus": ("common/kohlschutter__junixsocket-116/format_test_log.py",),
}


# Additional files required by specific tasks.
INSTANCE_FIXTURES = {
    "lwjgl__lwjgl3-409": ("common/kohlschutter__junixsocket-116/format_test_log.py",),
    "ninia__jep-40": ("ninia__jep/format_test_log.py",),
    "ninia__jep-22": (
        "common/kohlschutter__junixsocket-116/format_test_log.py",
        "ninia__jep/092/run_tests_verbose.py",
    ),
    "ninia__jep-17": (
        "common/kohlschutter__junixsocket-116/format_test_log.py",
        "ninia__jep/092/run_tests_verbose.py",
    ),
}
