"""Generation settings for the Python–C cohort."""

from .constants import REMOVE_ORIGIN_HEAD
from importlib.resources import files

COHORTS = {"python50"}
FAST_HISTOGRAM_BASE = {
    "base_image": "public.ecr.aws/docker/library/python:3.6.15-buster@sha256:56ba32a1c5aa030914cc957f1c9fe58d9d462bdf89a1e5f2b4dbdda68085327e",
    "apt_setup": r"""# Debian Buster packages are served from the signed archive.
RUN printf '%s\n' \
    'deb [check-valid-until=no] https://archive.debian.org/debian buster main' \
    'deb [check-valid-until=no] https://archive.debian.org/debian-security buster/updates main' \
    > /etc/apt/sources.list""",
}
BUSTER_GIT_CLEANUP = "# Git 2.20.1 can fail during gc if origin/HEAD is left dangling.\n" + REMOVE_ORIGIN_HEAD
BIONIC_GIT_CLEANUP = "# Git 2.17.1 can fail during gc if origin/HEAD is left dangling.\n" + REMOVE_ORIGIN_HEAD
PYSQLITE_BUILD = "python2.7 setup.py build_ext --force build_py --force"

JPY_IMAGE = {
    "base_image": "public.ecr.aws/ubuntu/ubuntu:18.04@sha256:975b418c2c6c72bdfb978ac631c3fae2f42b752f5ab29dec706a01f3f6acc14b",
    "system_packages": ("build-essential", "python2.7", "python2.7-dev", "openjdk-8-jdk-headless"),
    "environment_setup": r"""ENV PYTHONUNBUFFERED=1 LC_ALL=C.UTF-8 LANG=C.UTF-8 JAVA_HOME=/usr/lib/jvm/java-8-openjdk-amd64 PYTHONPATH=/testbed:/testbed/src/main/python PYTHONDONTWRITEBYTECODE=1

ADD --checksum=sha256:217ae5161a0e08c0fb873858806e3478c9775caffce5168b50ec885e358c199d https://files.pythonhosted.org/packages/27/79/8a850fe3496446ff0d584327ae44e7500daf6764ca1a382d2d02789accf7/pip-20.3.4-py2.py3-none-any.whl /tmp/pip-bootstrap.whl
RUN PYTHONPATH=/tmp/pip-bootstrap.whl python2.7 -m pip install --no-cache-dir pip==20.3.4 setuptools==44.1.1 wheel==0.37.1 && rm /tmp/pip-bootstrap.whl

ADD --checksum=sha256:7a9cdf674fc1703d6382f5f330b3d110ea1b512b51f1652846d9e4e8a588d766 https://repo.maven.apache.org/maven2/org/apache/maven/apache-maven/3.9.9/apache-maven-3.9.9-bin.tar.gz /tmp/apache-maven.tar.gz
RUN tar -xzf /tmp/apache-maven.tar.gz -C /opt && mv /opt/apache-maven-3.9.9 /opt/maven && rm /tmp/apache-maven.tar.gz
ENV MAVEN_HOME=/opt/maven PATH=/opt/maven/bin:${PATH}""",
    "before_remote_remove": BIONIC_GIT_CLEANUP,
    "project_setup": r"""python2.7 setup.py clean build_ext --inplace --force
python2.7 -c 'import jpy, jpyutil; print(jpy.__file__); assert jpy.__file__.startswith("/testbed/"); jpyutil.init_jvm(); assert jpy.has_jvm()'
printf '%s\n' '/build/' '/target/' '/src/main/python/*.so' >> .git/info/exclude
# Warm Maven dependencies with retries so eval.sh can compile offline.
mvn -B clean test-compile || mvn -B clean test-compile || mvn -B clean test-compile || mvn -B clean test-compile || mvn -B clean test-compile
mvn -o -B clean test-compile""",
    "runtime_settings": "COPY run_unittest.py /opt/clb/run_unittest.py",
}

NUMPY_DEBUG_IMAGE = {
    "base_image": "ubuntu:20.04@sha256:8feb4d8ca5354def3d8fce243717141ce31e2c428701f6682bd2fafe15388214",
    "shallow_checkout": True,
    "system_packages": (
        "build-essential", "gfortran", "libopenblas-dev", "pkg-config",
        "python3.8-dbg", "python3.8-dev", "python3-pip", "python3-setuptools",
    ),
    "environment_setup": r"""ENV OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONUNBUFFERED=1 LC_ALL=C.UTF-8

RUN python3.8-dbg -m pip install --no-cache-dir \
    pip==24.0 setuptools==59.8.0 wheel==0.41.3 \
    Cython==0.29.36 hypothesis==5.14.0 pytz==2020.1 \
    pytest==5.4.2 pytest-env==0.6.2 pytest-leaks==0.3.1""",
    "project_setup": "python3.8-dbg runtests.py -j 4 --build-only",
}
NUMPY_DEBUG_IMAGE_HTTPS = {
    **NUMPY_DEBUG_IMAGE,
    "apt_setup": (
        "RUN sed -i "
        "-e 's|http://archive.ubuntu.com/ubuntu|http://old-releases.ubuntu.com/ubuntu|g' "
        "-e 's|http://security.ubuntu.com/ubuntu|http://old-releases.ubuntu.com/ubuntu|g' "
        "/etc/apt/sources.list && "
        "printf '%s\\n' "
        "'Acquire::Retries \"5\";' "
        "'Acquire::Check-Valid-Until \"false\";' "
        "> /etc/apt/apt.conf.d/80retries"
    ),
}

PYGAME_SDL2_IMAGE = {
    "base_image": "public.ecr.aws/docker/library/python:3.8.20-bullseye@sha256:11da1db2f485e2560be9817f92932a29f68fefc332b0167e8c51ae308ee23337",
    "shallow_checkout": True,
    "apt_install_options": ("--no-install-recommends", "--allow-downgrades"),
    "apt_setup": r"""RUN sed -i '/bullseye-security/d; s|http://deb.debian.org|https://deb.debian.org|g' /etc/apt/sources.list && \
    printf '%s\n' 'Acquire::Retries "5";' 'APT::Update::Error-Mode "any";' > /etc/apt/apt.conf.d/80retries""",
    "system_packages": (
        "build-essential", "libudev1=247.3-7+deb11u5", "libudev-dev=247.3-7+deb11u5",
        "libsdl2-2.0-0=2.0.14+dfsg2-3+deb11u1", "libsdl2-dev=2.0.14+dfsg2-3+deb11u1",
        "libsdl2-image-dev", "libsdl2-mixer-dev",
        "libsdl2-ttf-dev", "libfreetype6-dev", "libportmidi-dev",
    ),
    "environment_setup": r"""ENV PYTHONUNBUFFERED=1 LC_ALL=C.UTF-8 PYTHONPATH=/testbed/build/local SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy PYGAME_HIDE_SUPPORT_PROMPT=1

RUN python -m pip install --no-cache-dir pip==24.3.1 setuptools==68.2.2 wheel==0.42.0""",
}

PYGAME_SDL2_XVFB_IMAGE = {
    **PYGAME_SDL2_IMAGE,
    "system_packages": (*PYGAME_SDL2_IMAGE["system_packages"], "xvfb", "xauth"),
    "environment_setup": PYGAME_SDL2_IMAGE["environment_setup"].replace(
        "SDL_VIDEODRIVER=dummy", "SDL_VIDEODRIVER=x11",
    ),
}

IMAGE_RECIPES = {
    "astrofrog__fast-histogram-21": {
        **FAST_HISTOGRAM_BASE,
        "environment_setup": r"""ENV PYTHONUNBUFFERED=1 LC_ALL=C.UTF-8 LANG=C.UTF-8 PYTHONPATH=/testbed

RUN python -m pip install --no-cache-dir \
    pip==21.3.1 setuptools==59.6.0 wheel==0.37.1 \
    numpy==1.14.5 pytest==3.6.3 hypothesis==3.66.32 coverage==4.5.1 \
    attrs==19.3.0 py==1.5.4 pluggy==0.6.0 atomicwrites==1.1.5 \
    more-itertools==4.2.0 six==1.11.0 sortedcontainers==2.1.0""",
        "before_remote_remove": BUSTER_GIT_CLEANUP,
        "project_setup": r"""python setup.py build_ext --inplace --force
python -c 'import fast_histogram as pkg, fast_histogram._histogram_core as native, numpy; print(pkg.__version__, numpy.__version__, native.__file__); assert pkg.__version__ == "0.5.dev0"; assert numpy.__version__ == "1.14.5"; assert native.__file__.startswith("/testbed/fast_histogram/_histogram_core.")'
git checkout HEAD -- .
printf '%s\n' '/build/' '**/__pycache__/' '*.pyc' '*.so' '/fast_histogram.egg-info/' >> .git/info/exclude""",
    },
    "astrofrog__fast-histogram-52": {
        **FAST_HISTOGRAM_BASE,
        "environment_setup": r"""ENV PYTHONUNBUFFERED=1 LC_ALL=C.UTF-8 LANG=C.UTF-8 PYTHONPATH=/testbed

RUN python -m pip install --no-cache-dir \
    pip==21.3.1 setuptools==59.6.0 wheel==0.37.1 setuptools_scm==3.3.3 \
    numpy==1.15.4 pytest==5.4.2 hypothesis==5.16.0 attrs==19.3.0 \
    sortedcontainers==2.1.0 py==1.8.1 pluggy==0.13.1 packaging==20.4 \
    pyparsing==2.4.7 more-itertools==8.3.0 wcwidth==0.1.9 \
    importlib-metadata==1.6.0 zipp==3.1.0 six==1.15.0""",
        "before_remote_remove": (
            """# setuptools_scm uses v0.8 to derive the package version.
test "$(git rev-parse 'refs/tags/v0.8^{commit}')" = "$BASE_COMMIT"
""" + BUSTER_GIT_CLEANUP
        ),
        "project_setup": r"""python setup.py build_ext --inplace --force
python -c 'import fast_histogram as pkg, fast_histogram._histogram_core as native, numpy; print(pkg.__version__, numpy.__version__, native.__file__); assert pkg.__version__ == "0.8"; assert numpy.__version__ == "1.15.4"; assert native.__file__.startswith("/testbed/fast_histogram/_histogram_core.")'
git checkout HEAD -- .
printf '%s\n' '/build/' '**/__pycache__/' '*.pyc' '*.so' '/fast_histogram/version.py' '/fast_histogram.egg-info/' >> .git/info/exclude""",
    },
    "bcdev__jpy-52": JPY_IMAGE,
    "bcdev__jpy-54": JPY_IMAGE,
    "bcdev__jpy-64": {
        **JPY_IMAGE,
        "base_image": PYGAME_SDL2_IMAGE["base_image"],
        "install_apt_packages": False,
        "apt_setup": "",
        "environment_setup": r"""COPY --from=docker.io/library/eclipse-temurin:8-jdk-jammy@sha256:d57e5d0e3e5dd4cabb74feccfdb36249a58c76a3354a33ee8737813df93b7e0d /opt/java/openjdk /opt/java/openjdk
ENV PYTHONUNBUFFERED=1 LC_ALL=C.UTF-8 LANG=C.UTF-8 JAVA_HOME=/opt/java/openjdk PYTHONPATH=/testbed:/testbed/src/main/python PYTHONDONTWRITEBYTECODE=1

ADD --checksum=sha256:7a9cdf674fc1703d6382f5f330b3d110ea1b512b51f1652846d9e4e8a588d766 https://repo.maven.apache.org/maven2/org/apache/maven/apache-maven/3.9.9/apache-maven-3.9.9-bin.tar.gz /tmp/apache-maven.tar.gz
RUN tar -xzf /tmp/apache-maven.tar.gz -C /opt && mv /opt/apache-maven-3.9.9 /opt/maven && rm /tmp/apache-maven.tar.gz
ENV MAVEN_HOME=/opt/maven PATH=/opt/java/openjdk/bin:/opt/maven/bin:${PATH}""",
        "project_setup": JPY_IMAGE["project_setup"].replace(
            "python2.7", "python3"
        ).replace(
            "import jpy, jpyutil; print(jpy.__file__); assert jpy.__file__.startswith(\"/testbed/\")",
            "import os, jpy, jpyutil; print(jpy.__file__); assert os.path.abspath(jpy.__file__).startswith(\"/testbed/\")",
        ).replace(
            "'/src/main/python/*.so'",
            "'/*.so' '/src/main/python/*.so'",
        ),
    },
    "cheetahtemplate3__cheetah3-26": {
        "base_image": "quay.io/pypa/manylinux2010_x86_64@sha256:3b5eb5ab9bc73b93740ae4eda9962078951cd3bb7efe837b770360e78c7366fb",
        "install_apt_packages": False,
        "environment_setup": r"""ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8

ADD --checksum=sha256:cf3098950cb4d853ad95c0841f1f9c6d3dc102dccfcacd521d93925208b76ac8 https://www.openssl.org/source/old/1.1.1/openssl-1.1.1w.tar.gz /tmp/openssl.tgz
RUN tar -xzf /tmp/openssl.tgz -C /tmp \
    && cd /tmp/openssl-1.1.1w \
    && ./config --prefix=/opt/openssl --openssldir=/etc/pki/tls shared >/tmp/openssl-configure.log \
    && make -j4 >/tmp/openssl-make.log 2>&1 \
    && make install_sw >/tmp/openssl-install.log 2>&1 \
    && rm -rf /tmp/openssl-1.1.1w /tmp/openssl.tgz
ENV LD_LIBRARY_PATH=/opt/openssl/lib:${LD_LIBRARY_PATH} SSL_CERT_FILE=/etc/pki/tls/certs/ca-bundle.crt

ADD --checksum=sha256:da3080e3b488f648a3d7a4560ddee895284c3380b11d6de75edb986526b9a814 https://www.python.org/ftp/python/2.7.18/Python-2.7.18.tgz /tmp/python.tgz
RUN tar -xzf /tmp/python.tgz -C /tmp \
    && cd /tmp/Python-2.7.18 \
    && CPPFLAGS=-I/opt/openssl/include LDFLAGS=-L/opt/openssl/lib \
       ./configure --prefix=/opt/python27 --enable-unicode=ucs4 --with-ensurepip=install >/tmp/python-configure.log \
    && make -j4 >/tmp/python-make.log 2>&1 \
    && make install >/tmp/python-install.log 2>&1 \
    && /opt/python27/bin/python2.7 -c 'import ssl; print(ssl.OPENSSL_VERSION)' \
    && rm -rf /tmp/Python-2.7.18 /tmp/python.tgz
ENV PATH=/opt/python27/bin:${PATH}
RUN python2.7 -m pip install --no-cache-dir pip==20.3.4 setuptools==43.0.0 wheel==0.37.1""",
        "project_setup": r"""python2.7 setup.py build_ext --inplace --force
python2.7 -c 'import inspect; import Cheetah.NameMapper as nm; import Cheetah._namemapper as cnm; assert nm.valueFromSearchList is cnm.valueFromSearchList; assert inspect.isbuiltin(nm.valueFromSearchList); print(cnm.__file__)'
grep -Fx 'CentOS release 6.10 (Final)' /etc/centos-release""",
    },
    "ghaering__pysqlite-33": {
        "base_image": "public.ecr.aws/ubuntu/ubuntu:18.04@sha256:975b418c2c6c72bdfb978ac631c3fae2f42b752f5ab29dec706a01f3f6acc14b",
        "system_packages": ("build-essential", "pkg-config", "python-minimal", "python2.7", "python2.7-dev", "libsqlite3-dev"),
        "environment_setup": "ENV PYTHONUNBUFFERED=1 LC_ALL=C.UTF-8 LANG=C.UTF-8 PYTHONPATH=/testbed/build/lib.linux-x86_64-2.7",
        "before_remote_remove": BIONIC_GIT_CLEANUP,
        "project_setup": PYSQLITE_BUILD + r"""
python2.7 -c "import pysqlite2.dbapi2 as db,pysqlite2._sqlite as native; print(db.version,db.sqlite_version,native.__file__); assert db.version == '2.6.3'; assert native.__file__.startswith('/testbed/build/lib.linux-x86_64-2.7/pysqlite2/_sqlite')"
git checkout HEAD -- .
printf '%s\n' '/build/' '*.pyc' >> .git/info/exclude""",
    },
    "numpy__numpy-16351": NUMPY_DEBUG_IMAGE,
    "numpy__numpy-16276": NUMPY_DEBUG_IMAGE,
    "numpy__numpy-15164": NUMPY_DEBUG_IMAGE,
    "numpy__numpy-14585": {
        **NUMPY_DEBUG_IMAGE,
        "runtime_settings": "RUN python3.8-dbg -m pip install --no-cache-dir pytest-forked==1.3.0",
    },
    "numpy__numpy-14393": NUMPY_DEBUG_IMAGE,
    "numpy__numpy-14240": NUMPY_DEBUG_IMAGE,
    "numpy__numpy-12805": NUMPY_DEBUG_IMAGE,
    "numpy__numpy-11684": NUMPY_DEBUG_IMAGE,
    "numpy__numpy-1523": {
        "base_image": "public.ecr.aws/ubuntu/ubuntu:18.04@sha256:975b418c2c6c72bdfb978ac631c3fae2f42b752f5ab29dec706a01f3f6acc14b",
        "shallow_checkout": True,
        "system_packages": (
            "build-essential", "gfortran", "libatlas-base-dev", "python2.7",
            "python2.7-dev", "python-nose", "python-setuptools",
        ),
        "environment_setup": "ENV OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONUNBUFFERED=1 LC_ALL=C.UTF-8",
        "before_remote_remove": BIONIC_GIT_CLEANUP,
        "project_setup": r"""sed -i '5i from distutils.errors import DistutilsExecError' numpy/distutils/ccompiler.py
python2.7 setup.py build_ext -i
python2.7 -c 'import os, numpy; print(numpy.__version__); print(numpy.core.multiarray.__file__); assert os.path.realpath(numpy.core.multiarray.__file__).startswith("/testbed/")'
git checkout HEAD -- .
git status --porcelain | sed 's/^?? //' >> .git/info/exclude""",
    },
    "pygame__pygame-2398": {
        **PYGAME_SDL2_IMAGE,
        "project_setup": r"""python setup.py build --build-lib /testbed/build/local --build-temp /testbed/build/temp --force
python -c 'import pygame, pygame.event, pygame.time; print(pygame.version.ver, pygame.get_sdl_version()); assert pygame.version.ver == "2.0.1.dev1"; assert pygame.time.__file__.startswith("/testbed/build/local/pygame/")'
git checkout HEAD -- .""",
    },
    "pygame__pygame-2927": {
        **PYGAME_SDL2_IMAGE,
        "project_setup": r"""python setup.py build --build-lib /testbed/build/local --build-temp /testbed/build/temp --force
python -c 'import pygame, pygame.draw; print(pygame.version.ver, pygame.get_sdl_version()); assert pygame.version.ver == "2.1.1.dev1"; assert pygame.draw.__file__.startswith("/testbed/build/local/pygame/")'
git checkout HEAD -- .""",
    },
    "pygame__pygame-702": {
        **PYGAME_SDL2_XVFB_IMAGE,
        "project_setup": r"""python setup.py -auto -sdl2 -config
python setup.py build --build-lib /testbed/build/local --build-temp /testbed/build/temp --force
cp src_py/freesansbold.ttf /testbed/build/local/pygame/freesansbold.ttf
python -c 'import pygame, pygame._freetype; print(pygame.version.ver, pygame.get_sdl_version()); assert pygame.version.ver == "1.9.5.dev0"; assert pygame._freetype.__file__.startswith("/testbed/build/local/pygame/")'
git checkout HEAD -- .""",
    },
    "pygame__pygame-804": {
        **PYGAME_SDL2_XVFB_IMAGE,
        "project_setup": r"""python setup.py -auto -sdl2 -config
python setup.py build --build-lib /testbed/build/local --build-temp /testbed/build/temp --force
cp src_py/freesansbold.ttf /testbed/build/local/pygame/freesansbold.ttf
python -c 'import pygame, pygame.event; print(pygame.version.ver, pygame.get_sdl_version()); assert pygame.version.ver == "1.9.5.dev0"; assert pygame.event.__file__.startswith("/testbed/build/local/pygame/")'
git checkout HEAD -- .""",
    },
    "pygame__pygame-515": {
        **PYGAME_SDL2_XVFB_IMAGE,
        "project_setup": r"""python setup.py -auto -sdl2 -config
python setup.py build --build-lib /testbed/build/local --build-temp /testbed/build/temp --force
cp src_py/freesansbold.ttf /testbed/build/local/pygame/freesansbold.ttf
python -c 'import pygame, pygame.draw; print(pygame.version.ver, pygame.get_sdl_version()); assert pygame.version.ver == "1.9.5.dev0"; assert pygame.draw.__file__.startswith("/testbed/build/local/pygame/")'
git checkout HEAD -- .""",
    },
    "pygame__pygame-180": {
        **PYGAME_SDL2_IMAGE,
        "system_packages": (
            "build-essential", "libudev1=247.3-7+deb11u5", "libudev-dev=247.3-7+deb11u5",
            "libsdl1.2debian=1.2.15+dfsg2-6", "libsdl1.2-dev=1.2.15+dfsg2-6",
            "libsdl-image1.2-dev=1.2.12-12", "libsdl-mixer1.2-dev=1.2.12-16+b1",
            "libsdl-ttf2.0-dev=2.0.11-6", "libsmpeg-dev=0.4.5+cvs20030824-9", "libfreetype6-dev",
        ),
        "project_setup": r"""python config.py -auto
python setup.py build --build-lib /testbed/build/local --build-temp /testbed/build/temp --force
cp lib/freesansbold.ttf /testbed/build/local/pygame/freesansbold.ttf
python -c 'import pygame, pygame.surface; print(pygame.version.ver, pygame.get_sdl_version()); assert pygame.version.ver == "1.9.2a0"; assert pygame.surface.__file__.startswith("/testbed/build/local/pygame/")'
git checkout HEAD -- .
printf '%s\n' '/build/' '/Setup' '**/__pycache__/' '*.pyc' '/lib/version.py' '/pygame.egg-info/' >> .git/info/exclude""",
    },
    "numpy__numpy-12814": {
        **NUMPY_DEBUG_IMAGE,
        "runtime_settings": "RUN python3.8-dbg -m pip install --no-cache-dir pytest-forked==1.3.0",
    },
}
IMAGE_RECIPES["pygame__pygame-242"] = {
    **IMAGE_RECIPES["pygame__pygame-180"],
    "system_packages": (*IMAGE_RECIPES["pygame__pygame-180"]["system_packages"], "pkg-config"),
    "environment_setup": PYGAME_SDL2_IMAGE["environment_setup"] + r"""

RUN printf '%s\n' '#!/bin/sh' 'case "$1" in' \
    '  --ftversion) exec pkg-config --modversion freetype2 ;;' \
    '  --cflags|--libs) exec pkg-config "$1" freetype2 ;;' \
    '  *) exit 2 ;;' 'esac' > /usr/local/bin/freetype-config && chmod 755 /usr/local/bin/freetype-config""",
    "project_setup": IMAGE_RECIPES["pygame__pygame-180"]["project_setup"].replace(
        "pygame.surface", "pygame._freetype",
    ),
}
IMAGE_RECIPES["pygame__pygame-243"] = IMAGE_RECIPES["pygame__pygame-242"]
IMAGE_RECIPES["pygame__pygame-93"] = {
    **IMAGE_RECIPES["pygame__pygame-180"],
    "project_setup": IMAGE_RECIPES["pygame__pygame-180"]["project_setup"].replace("1.9.2a0", "1.9.2pre"),
}
PILOT_NORMALIZERS = {
    "scipy__scipy-13095": "python /opt/clb-pilot/normalize_results.py pytest",
}
IMAGE_RECIPES["pygobject__pycairo-50"] = {
    **FAST_HISTOGRAM_BASE,
    "shallow_checkout": True,
    "system_packages": ("build-essential", "pkg-config", "libcairo2-dev"),
    "environment_setup": r"""ENV PYTHONUNBUFFERED=1 LC_ALL=C.UTF-8 PYTHONPATH=/testbed

RUN python -m pip install --no-cache-dir pip==21.3.1 setuptools==59.6.0 wheel==0.37.1 pytest==3.1.3 py==1.4.34 pytest-forked==1.0.2""",
    "before_remote_remove": BUSTER_GIT_CLEANUP,
    "project_setup": r"""python setup.py build_ext --inplace --force
python -c 'import cairo, cairo._cairo as native; print(cairo.version, cairo.cairo_version_string(), native.__file__); assert cairo.version == "1.13.4"; assert native.__file__.startswith("/testbed/cairo/_cairo.")'
git checkout HEAD -- .
printf '%s\n' '/build/' '**/__pycache__/' '*.pyc' '*.so' '/cairo/config.h' '/pycairo.egg-info/' >> .git/info/exclude""",
}

IMAGE_RECIPES["pygobject__pycairo-48"] = {
    **IMAGE_RECIPES["pygobject__pycairo-50"],
    "environment_setup": IMAGE_RECIPES["pygobject__pycairo-50"]["environment_setup"].replace(
        "pytest==3.1.3", "pytest==3.0.7",
    ).replace(" pytest-forked==1.0.2", ""),
    "project_setup": IMAGE_RECIPES["pygobject__pycairo-50"]["project_setup"].replace("1.13.4", "1.14.1"),
}
IMAGE_RECIPES["pygobject__pycairo-57"] = {
    **IMAGE_RECIPES["pygobject__pycairo-50"],
    "project_setup": IMAGE_RECIPES["pygobject__pycairo-50"]["project_setup"].replace("1.13.4", "1.14.1"),
}
IMAGE_RECIPES["pygobject__pycairo-9"] = {
    **IMAGE_RECIPES["pygobject__pycairo-50"],
    "project_setup": IMAGE_RECIPES["pygobject__pycairo-50"]["project_setup"].replace("1.13.4", "1.11.1"),
}
IMAGE_RECIPES["pygobject__pycairo-11"] = IMAGE_RECIPES["pygobject__pycairo-9"]

ITERATION_UTILITIES_IMAGE = {
    "base_image": FAST_HISTOGRAM_BASE["base_image"],
    "shallow_checkout": True,
    "install_apt_packages": False,
    "environment_setup": r"""ENV PYTHONUNBUFFERED=1 LC_ALL=C.UTF-8 PYTHONPATH=/testbed

RUN python -m pip install --no-cache-dir pytest==3.1.3 py==1.4.34 pytest-forked==1.0.2""",
    "project_setup": r"""python setup.py build_ext --inplace --force
python -c 'import os, iteration_utilities; print(iteration_utilities.__version__, iteration_utilities.__file__); assert os.path.abspath(iteration_utilities.__file__).startswith("/testbed/")'
git checkout HEAD -- .
printf '%s\n' '/build/' '**/__pycache__/' '*.pyc' '*.so' '/iteration_utilities.egg-info/' >> .git/info/exclude""",
}
for _iu_pr in (157, 176, 192, 198, 200):
    IMAGE_RECIPES[f"mseifert04__iteration_utilities-{_iu_pr}"] = ITERATION_UTILITIES_IMAGE

PYTHON_ZSTD_IMAGE = {
    "base_image": PYGAME_SDL2_IMAGE["base_image"],
    "shallow_checkout": True,
    "install_apt_packages": False,
    "environment_setup": "ENV PYTHONUNBUFFERED=1 LC_ALL=C.UTF-8 PYTHONPATH=/testbed/src:/testbed",
    "project_setup": r"""git submodule update --init --depth 1
git -C zstd remote remove origin
python setup.py build_ext --inplace --force
python -c 'import os, zstd; print(zstd.version(), zstd.ZSTD_version(), zstd.__file__); assert os.path.abspath(zstd.__file__).startswith("/testbed/")'
git checkout HEAD -- .
printf '%s\n' '/build/' '**/__pycache__/' '*.pyc' '*.so' '/zstd.egg-info/' >> .git/info/exclude""",
}
IMAGE_RECIPES["sergey-dryabzhinsky__python-zstd-26"] = PYTHON_ZSTD_IMAGE
IMAGE_RECIPES["sergey-dryabzhinsky__python-zstd-96"] = PYTHON_ZSTD_IMAGE
IMAGE_RECIPES["pygobject__pycairo-42"] = {
    **IMAGE_RECIPES["pygobject__pycairo-48"],
    "project_setup": IMAGE_RECIPES["pygobject__pycairo-48"]["project_setup"].replace("1.14.1", "1.13.3"),
}
IMAGE_RECIPES["python-pillow__pillow-7257"] = {
    "base_image": PYGAME_SDL2_IMAGE["base_image"],
    "shallow_checkout": True,
    "apt_setup": PYGAME_SDL2_IMAGE["apt_setup"],
    "apt_install_options": ("--no-install-recommends",),
    "system_packages": ("build-essential", "libjpeg62-turbo-dev", "zlib1g-dev", "libfreetype6-dev"),
    "environment_setup": r"""ENV PYTHONUNBUFFERED=1 LC_ALL=C.UTF-8 PYTHONPATH=/testbed/src MAX_CONCURRENCY=4

RUN python -m pip install --no-cache-dir pip==24.3.1 setuptools==68.2.2 wheel==0.42.0 \
    pytest==7.4.4 packaging==23.2 pluggy==1.3.0 iniconfig==2.0.0 exceptiongroup==1.2.2 tomli==2.0.1""",
    "project_setup": r"""python setup.py build_ext --inplace --force
python -c 'import PIL; from PIL import _imaging, features; print(PIL.__version__, _imaging.__file__); assert _imaging.__file__.startswith("/testbed/src/PIL/"); assert all(features.check(name) for name in ("jpg", "zlib", "freetype2"))'
git checkout HEAD -- .
printf '%s\n' '/build/' '**/__pycache__/' '*.pyc' '*.so' '/src/Pillow.egg-info/' >> .git/info/exclude""",
}
IMAGE_RECIPES["python-pillow__pillow-6874"] = IMAGE_RECIPES["python-pillow__pillow-7257"]
IMAGE_RECIPES["python-pillow__pillow-5633"] = {
    **IMAGE_RECIPES["python-pillow__pillow-7257"],
    "system_packages": (*IMAGE_RECIPES["python-pillow__pillow-7257"]["system_packages"], "libopenjp2-7-dev", "libtiff-dev"),
    "project_setup": IMAGE_RECIPES["python-pillow__pillow-7257"]["project_setup"].replace(
        '("jpg", "zlib", "freetype2")', '("jpg", "zlib", "freetype2", "jpg_2000", "libtiff")',
    ),
}
IMAGE_RECIPES["python-pillow__pillow-5613"] = IMAGE_RECIPES["python-pillow__pillow-5633"]
IMAGE_RECIPES["python-pillow__pillow-5408"] = IMAGE_RECIPES["python-pillow__pillow-5633"]
IMAGE_RECIPES["python-pillow__pillow-5274"] = {
    **IMAGE_RECIPES["python-pillow__pillow-5633"],
    "environment_setup": IMAGE_RECIPES["python-pillow__pillow-5633"]["environment_setup"] + "\n\nRUN python -m pip install --no-cache-dir pytest-forked==1.6.0 py==1.11.0",
}
IMAGE_RECIPES["python-pillow__pillow-2634"] = {
    **IMAGE_RECIPES["python-pillow__pillow-5633"],
    "environment_setup": "ENV PYTHONUNBUFFERED=1 LC_ALL=C.UTF-8 PYTHONPATH=/testbed:/testbed/Tests MAX_CONCURRENCY=4\n\n"
        + PYGAME_SDL2_IMAGE["environment_setup"].split("\n\n", 1)[1],
    "project_setup": IMAGE_RECIPES["python-pillow__pillow-5633"]["project_setup"].replace("/testbed/src/PIL/", "/testbed/PIL/"),
}
IMAGE_RECIPES["python-pillow__pillow-574"] = {
    **IMAGE_RECIPES["python-pillow__pillow-2634"],
    "environment_setup": IMAGE_RECIPES["python-pillow__pillow-2634"]["environment_setup"]
        + "\n\nRUN <<'EOF_NATIVE_TESTER'\nmkdir -p /opt\ncat > /opt/pillow-native-tester.patch <<'PATCH_NATIVE_TESTER'\n"
        + files(__package__).joinpath("fixtures/python-pillow__pillow/574/native-tester.patch").read_text()
        + "PATCH_NATIVE_TESTER\nEOF_NATIVE_TESTER",
    "project_setup": r"""python setup.py build_ext --inplace --force
python -c 'import PIL; from PIL import Image; print(PIL.PILLOW_VERSION, Image.core.__file__); assert Image.core.PILLOW_VERSION == PIL.PILLOW_VERSION; assert Image.core.__file__.startswith("/testbed/PIL/")'
git checkout HEAD -- .
printf '%s\n' '/build/' '**/__pycache__/' '*.pyc' '*.so' '/Pillow.egg-info/' >> .git/info/exclude""",
}
IMAGE_RECIPES["scipy__scipy-14327"] = {
    "base_image": PYGAME_SDL2_IMAGE["base_image"],
    "shallow_checkout": True,
    "apt_setup": PYGAME_SDL2_IMAGE["apt_setup"],
    "apt_install_options": ("--no-install-recommends",),
    "system_packages": ("build-essential", "gfortran", "libopenblas-dev", "pkg-config"),
    "environment_setup": r"""ENV OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 NPY_NUM_BUILD_JOBS=4 \
    PYTHONUNBUFFERED=1 LC_ALL=C.UTF-8 SCIPY_USE_PYTHRAN=0 \
    CFLAGS="-O0 -g0 -fsanitize=bounds -fno-sanitize-recover=bounds" \
    CXXFLAGS="-O0 -g0" FFLAGS="-O0 -g0" LDFLAGS="-fsanitize=bounds" \
    UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1

RUN python -m pip install --no-cache-dir pip==24.3.1 setuptools==59.6.0 wheel==0.42.0 && \
    python -m pip install --no-cache-dir numpy==1.19.5 Cython==0.29.36 pybind11==2.6.1 \
    pytest==7.4.4 pytest-forked==1.6.0 py==1.11.0 packaging==23.2 pluggy==1.3.0 \
    iniconfig==2.0.0 exceptiongroup==1.2.2 tomli==2.0.1""",
    "before_remote_remove": r"""git submodule update --init --depth=1 scipy/_lib/boost
test "$(git -C scipy/_lib/boost rev-parse HEAD)" = 2110ce20e59917b85b12059b3ddd8b133549f662
git -C scipy/_lib/boost remote remove origin""",
    "project_setup": r"""python setup.py build_ext --inplace -j 4
python -c 'import scipy, scipy.signal; from scipy.signal import sigtools; print(scipy.__version__, sigtools.__file__); assert sigtools.__file__.startswith("/testbed/scipy/signal/")'
git checkout HEAD -- .
rm -f scipy/integrate/_dop-f2pywrappers.f scipy/integrate/lsoda-f2pywrappers.f scipy/integrate/vode-f2pywrappers.f
printf '%s\n' '/build/' '**/__pycache__/' '*.pyc' '*.so' '/scipy.egg-info/' >> .git/info/exclude""",
}
IMAGE_RECIPES["scipy__scipy-13095"] = {
    **IMAGE_RECIPES["scipy__scipy-14327"],
    "before_remote_remove": "",
    "environment_setup": r"""ENV OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 NPY_NUM_BUILD_JOBS=4 \
    PYTHONUNBUFFERED=1 LC_ALL=C.UTF-8 \
    CFLAGS="-O0 -g0" CXXFLAGS="-O0 -g0" FFLAGS="-O0 -g0"

RUN python -m pip install --no-cache-dir pip==24.3.1 setuptools==59.6.0 wheel==0.42.0 && \
    python -m pip install --no-cache-dir numpy==1.19.5 Cython==0.29.36 pybind11==2.6.2 \
    pytest==7.4.4 packaging==23.2 pluggy==1.3.0 iniconfig==2.0.0 \
    exceptiongroup==1.2.2 tomli==2.0.1""",
    "project_setup": r"""python setup.py build_ext --inplace -j 4
python -c 'import scipy; from scipy.ndimage import _nd_image; print(scipy.__version__, _nd_image.__file__); assert _nd_image.__file__.startswith("/testbed/scipy/ndimage/")'
git checkout HEAD -- .
rm -f scipy/integrate/_dop-f2pywrappers.f scipy/integrate/lsoda-f2pywrappers.f scipy/integrate/vode-f2pywrappers.f
printf '%s\n' '/build/' '**/__pycache__/' '*.pyc' '*.so' '/scipy.egg-info/' >> .git/info/exclude""",
}
IMAGE_RECIPES["scipy__scipy-12703"] = {
    **IMAGE_RECIPES["scipy__scipy-13095"],
    "environment_setup": IMAGE_RECIPES["scipy__scipy-13095"]["environment_setup"].replace(
        "numpy==1.19.5", "numpy==1.17.5",
    ).replace("pybind11==2.6.2", "pybind11==2.6.1"),
    "runtime_settings": "RUN python -m pip install --no-cache-dir pytest-env==0.8.2",
    "project_setup": r"""python setup.py build_ext --inplace -j 4
python -c 'import importlib, scipy; from scipy import signal; native = importlib.import_module(signal.sepfir2d.__module__); print(scipy.__version__, native.__file__); assert native.__file__.startswith("/testbed/scipy/signal/")'
git checkout HEAD -- .
rm -f scipy/integrate/_dop-f2pywrappers.f scipy/integrate/lsoda-f2pywrappers.f scipy/integrate/vode-f2pywrappers.f
printf '%s\n' '/build/' '**/__pycache__/' '*.pyc' '*.so' '/scipy.egg-info/' >> .git/info/exclude""",
}
IMAGE_RECIPES["scipy__scipy-12562"] = {
    **IMAGE_RECIPES["scipy__scipy-12703"],
    "runtime_settings": "RUN python -m pip install --no-cache-dir pytest-env==0.8.2 pytest-forked==1.6.0 py==1.11.0",
    "project_setup": r"""python setup.py build_ext --inplace -j 4
python -c 'import scipy; from scipy.interpolate import _fitpack; print(scipy.__version__, _fitpack.__file__); assert _fitpack.__file__.startswith("/testbed/scipy/interpolate/")'
git checkout HEAD -- .
rm -f scipy/integrate/_dop-f2pywrappers.f scipy/integrate/lsoda-f2pywrappers.f scipy/integrate/vode-f2pywrappers.f
printf '%s\n' '/build/' '**/__pycache__/' '*.pyc' '*.so' '/scipy.egg-info/' >> .git/info/exclude""",
}
IMAGE_RECIPES["scipy__scipy-8822"] = {
    **IMAGE_RECIPES["scipy__scipy-12703"],
    # This pre-GCC-10 ARPACK uses argument ranks accepted by older gfortran.
    "environment_setup": IMAGE_RECIPES["scipy__scipy-12703"]["environment_setup"].replace(
        'FFLAGS="-O0 -g0"', 'FFLAGS="-O0 -g0 -fallow-argument-mismatch"',
    ),
    "runtime_settings": (
        "RUN python -m pip install --no-cache-dir --timeout 60 --retries 5 "
        "pytest==3.10.1 pluggy==0.13.1 pytest-env==0.6.2 nose==1.3.7 py==1.11.0 "
        "pytest-forked==1.6.0 pytest-xdist==1.27.0 execnet==1.9.0"
    ),
    "project_setup": r"""python setup.py build_ext --inplace -j 4
python -c 'import scipy; from scipy.integrate import _odepack; print(scipy.__version__, _odepack.__file__); assert _odepack.__file__.startswith("/testbed/scipy/integrate/")'

git checkout HEAD -- .
rm -f scipy/integrate/_dop-f2pywrappers.f scipy/integrate/lsoda-f2pywrappers.f scipy/integrate/vode-f2pywrappers.f
printf '%s\n' '/build/' '**/__pycache__/' '*.pyc' '*.so' '/scipy.egg-info/' >> .git/info/exclude""",
}
SCIPY_1269_BUILD = r"""(python setup.py build_ext --inplace -j 4 &&
    sed -i '/from numpy\._import_tools import PackageLoader/,/pkgload(verbose=SCIPY_IMPORT_VERBOSE,postpone=True)/d' build/py3k/scipy/__init__.py)"""
IMAGE_RECIPES["scipy__scipy-1269"] = {
    **IMAGE_RECIPES["scipy__scipy-8822"],
    "environment_setup": r"""ENV OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 NPY_NUM_BUILD_JOBS=4 \
    PYTHONUNBUFFERED=1 LC_ALL=C.UTF-8 \
    CFLAGS="-O0 -g0" CXXFLAGS="-O0 -g0" FFLAGS="-O0 -g0 -fallow-argument-mismatch -fPIC"

RUN python -m pip install --no-cache-dir --timeout 60 --retries 5 \
    pip==24.3.1 setuptools==59.6.0 wheel==0.42.0 && \
    python -m pip install --no-cache-dir --timeout 60 --retries 5 \
    numpy==1.17.5 Cython==0.29.36 pybind11==2.6.1 \
    pytest==3.10.1 pluggy==0.13.1 pytest-env==0.6.2 \
    nose==1.3.7 py==1.11.0 pytest-forked==1.6.0""",
    "runtime_settings": "",
    "project_setup": SCIPY_1269_BUILD + r"""
(cd build/py3k && python -c 'import scipy; from scipy.ndimage import _nd_image; print(scipy.__version__, _nd_image.__file__); assert _nd_image.__file__.startswith("/testbed/build/py3k/scipy/ndimage/")')
git checkout HEAD -- .
printf '%s\n' '/build/' '**/__pycache__/' '*.pyc' '*.so' '/scipy.egg-info/' >> .git/info/exclude""",
}
IMAGE_RECIPES["scipy__scipy-4143"] = {
    **FAST_HISTOGRAM_BASE,
    "shallow_checkout": True,
    "apt_install_options": ("--no-install-recommends",),
    "system_packages": ("build-essential", "gfortran", "libopenblas-dev", "pkg-config"),
    "environment_setup": r"""ENV OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 NPY_NUM_BUILD_JOBS=4 \
    PYTHONUNBUFFERED=1 LC_ALL=C.UTF-8 \
    CFLAGS="-O0 -g0" CXXFLAGS="-O0 -g0" FFLAGS="-O0 -g0 -fPIC"

RUN python -m pip install --no-cache-dir --timeout 60 --retries 5 \
    pip==21.3.1 setuptools==59.6.0 wheel==0.37.1 && \
    python -m pip install --no-cache-dir --timeout 60 --retries 5 \
    numpy==1.17.5 pytest==3.10.1 pluggy==0.13.1 py==1.11.0 \
    pytest-env==0.6.2 pytest-forked==1.4.0 nose==1.3.7 \
    attrs==22.2.0 more-itertools==8.14.0 atomicwrites==1.4.1 six==1.16.0

# The historical Cython compiler must run in its pure-Python mode on Python 3.6.
RUN python -m pip install --no-cache-dir --timeout 60 --retries 5 --no-binary=Cython \
    --global-option=--no-cython-compile Cython==0.21.2 && \
    python -c 'import Cython.Compiler.FlowControl as f; assert f.__file__.endswith(".py"); print(f.__file__)'""",
    "project_setup": r"""python setup.py build_ext --inplace -j 4
python -c 'import scipy; from scipy.ndimage import _nd_image; print(scipy.__version__, _nd_image.__file__); assert _nd_image.__file__.startswith("/testbed/scipy/ndimage/")'
git checkout HEAD -- .
rm -f scipy/integrate/_dop-f2pywrappers.f scipy/integrate/lsoda-f2pywrappers.f scipy/integrate/vode-f2pywrappers.f
printf '%s\n' '/build/' '**/__pycache__/' '*.pyc' '*.so' '/scipy.egg-info/' >> .git/info/exclude""",
}
IMAGE_RECIPES["spglib__spglib-195"] = {
    "base_image": "public.ecr.aws/docker/library/python:3.8.20-bullseye@sha256:11da1db2f485e2560be9817f92932a29f68fefc332b0167e8c51ae308ee23337",
    "shallow_checkout": True,
    "apt_install_options": ("--no-install-recommends",),
    "apt_setup": r"""RUN sed -i '/bullseye-security/d; s|http://deb.debian.org|https://deb.debian.org|g' /etc/apt/sources.list && \
    printf '%s\n' 'Acquire::Retries "5";' 'APT::Update::Error-Mode "any";' > /etc/apt/apt.conf.d/80retries""",
    "system_packages": ("build-essential",),
    "environment_setup": r"""ENV PYTHONUNBUFFERED=1 LC_ALL=C.UTF-8 LANG=C.UTF-8

RUN python -m pip install --no-cache-dir --timeout 60 --retries 5 cmake==3.22.6

RUN git init /opt/googletest \
    && cd /opt/googletest \
    && git remote add origin https://github.com/google/googletest.git \
    && git fetch --depth=1 --no-tags origin 58d77fa8070e8cec2dc1ed015d66b454c8d78850 \
    && git checkout --detach FETCH_HEAD \
    && git remote remove origin \
    && test "$(git rev-parse HEAD)" = 58d77fa8070e8cec2dc1ed015d66b454c8d78850""",
    "project_setup": r"""cmake -S test -B build -DFETCHCONTENT_SOURCE_DIR_GOOGLETEST=/opt/googletest
cmake --build build --target test_magnetic_symmetry --parallel 2
test -x /testbed/build/test_magnetic_symmetry
/testbed/build/test_magnetic_symmetry --gtest_list_tests
printf '%s\n' '/build/' >> .git/info/exclude""",
}
IMAGE_RECIPES["spglib__spglib-187"] = IMAGE_RECIPES["spglib__spglib-195"]
IMAGE_RECIPES["tskit-dev__tskit-637"] = {
    "base_image": "public.ecr.aws/docker/library/python:3.8.20-bullseye@sha256:11da1db2f485e2560be9817f92932a29f68fefc332b0167e8c51ae308ee23337",
    "shallow_checkout": True,
    "apt_setup": r"""RUN sed -i '/bullseye-security/d; s|http://deb.debian.org|https://deb.debian.org|g' /etc/apt/sources.list && \
    printf '%s\n' 'Acquire::Retries "5";' 'APT::Update::Error-Mode "any";' > /etc/apt/apt.conf.d/80retries""",
    "apt_install_options": ("--no-install-recommends", "--no-upgrade"),
    "system_packages": ("build-essential", "libgsl-dev=2.6+dfsg-2"),
    "environment_setup": r"""ENV PYTHONUNBUFFERED=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
    PYTHONPATH=/testbed/python LC_ALL=C.UTF-8 LANG=C.UTF-8

RUN python -m pip install --no-cache-dir --timeout 60 --retries 5 \
    pip==24.3.1 setuptools==59.6.0 wheel==0.42.0 && \
    python -m pip install --no-cache-dir --timeout 60 --retries 5 \
    numpy==1.19.5 h5py==2.10.0 attrs==20.3.0 jsonschema==3.2.0 \
    svgwrite==1.4.3 networkx==2.5.1 decorator==4.4.2 \
    pytest==7.4.4 packaging==23.2 pluggy==1.3.0 iniconfig==2.0.0 \
    exceptiongroup==1.2.2 tomli==2.0.1 six==1.17.0 pyrsistent==0.20.0 && \
    python -m pip install --no-cache-dir --timeout 60 --retries 5 --no-deps --no-build-isolation \
    kastore==0.2.2 msprime==0.7.4""",
    "before_remote_remove": r"""git submodule update --init --depth=1 c/subprojects/full-projects/kastore
test "$(git -C c/subprojects/full-projects/kastore rev-parse HEAD)" = "67c5a6af4b85ea263e5cab854d94b691949e88ae"
git -C c/subprojects/full-projects/kastore remote remove origin""",
    "project_setup": r"""printf '%s\n' 'python/build/' 'python/*.so' '**/__pycache__/' '.pytest_cache/' >> .git/info/exclude
(cd python && python setup.py build_ext --inplace)
python -c 'import tskit, msprime, _tskit; print(tskit.__version__, msprime.__version__); msprime.simulate(2, random_seed=1)'""",
}
IMAGE_RECIPES["ultrajson__ultrajson-426"] = {
    "base_image": "public.ecr.aws/docker/library/python:3.8.20-bullseye@sha256:11da1db2f485e2560be9817f92932a29f68fefc332b0167e8c51ae308ee23337",
    "apt_setup": r"""RUN sed -i '/bullseye-security/d; s|http://deb.debian.org|https://deb.debian.org|g' /etc/apt/sources.list && \
    printf '%s\n' 'Acquire::Retries "5";' 'APT::Update::Error-Mode "any";' > /etc/apt/apt.conf.d/80retries""",
    "apt_install_options": ("--no-install-recommends", "--no-upgrade"),
    "system_packages": ("gcc=4:10.2.1-1", "g++=4:10.2.1-1"),
    "environment_setup": r"""ENV PYTHONUNBUFFERED=1 LC_ALL=C.UTF-8 LANG=C.UTF-8 PYTHONPATH=/testbed

RUN python -m pip install --no-cache-dir --timeout 60 --retries 5 \
    pip==24.3.1 setuptools==68.2.2 wheel==0.42.0 setuptools_scm==6.4.2 \
    pytest==7.4.4 packaging==23.2 pluggy==1.3.0 iniconfig==2.0.0 \
    exceptiongroup==1.2.2 tomli==2.0.1""",
    "before_remote_remove": REMOVE_ORIGIN_HEAD,
    "project_setup": r"""test "$(git rev-parse 3.2.0)" = "090d7412cf298085bd8f41cde9bf983f3038496f"
test "$(git rev-list --count 3.2.0..HEAD)" = "2"
python setup.py build_ext -i --force
python -c 'import ujson; print(ujson.__version__, ujson.__file__); assert ujson.__version__ == "3.2.1.dev2"; assert ujson.__file__.startswith("/testbed/ujson.")'
git restore --source=HEAD --worktree -- .""",
}
IMAGE_RECIPES["ultrajson__ultrajson-441"] = {
    **IMAGE_RECIPES["ultrajson__ultrajson-426"],
    "project_setup": r"""test "$(git rev-parse 4.0.1)" = "0b5b6358893a4b593c2f977f67f1f7cce0dce0ec"
test "$(git rev-list --count 4.0.1..HEAD)" = "3"
python setup.py build_ext -i --force
python -c 'import ujson; print(ujson.__version__, ujson.__file__); assert ujson.__version__ == "4.0.2.dev3"; assert ujson.__file__.startswith("/testbed/ujson.")'
git restore --source=HEAD --worktree -- .""",
}
FAST_HISTOGRAM_BUILD = "python setup.py build_ext --inplace --force"
JPY_BUILD = (
    "python2.7 setup.py clean build_ext --inplace --force && mkdir -p target/test-classes "
    "&& javac -d target/test-classes src/main/java/org/jpy/annotations/*.java src/test/java/org/jpy/fixtures/*.java"
)
# Prepare Java classes through the project's Maven lifecycle; use the image's cache.
JPY_MAVEN_BUILD = (
    "python2.7 setup.py clean build_ext --inplace --force && mvn -o -B clean test-compile"
)
PYTEST_COMMAND = "pytest -vv --color=no -o console_output_style=classic"
NUMPY_RUNTESTS_COMMAND = (
    "python3.8-dbg runtests.py -j 4 \\\n    @NUMPY_TEST_SELECTORS@ \\\n"
    "    -- -vv --color=no -o console_output_style=classic 2>&1"
)
NUMPY_RUNTESTS_SLOW_COMMAND = NUMPY_RUNTESTS_COMMAND.replace(
    "-- -vv", "-- -vv -o markers=slow",
)
JPY_UNITTEST_COMMAND = "python2.7 /opt/clb/run_unittest.py"
NO_TEST_NODE_APPEND = {
    "ultrajson__ultrajson-441",
    "spglib__spglib-187",
    "spglib__spglib-195",
    "python-pillow__pillow-574",
    "python-pillow__pillow-2634",
    "cheetahtemplate3__cheetah3-26", "ghaering__pysqlite-33",
    "sergey-dryabzhinsky__python-zstd-26", "sergey-dryabzhinsky__python-zstd-96",
    "numpy__numpy-16351", "numpy__numpy-1523",
    "pygame__pygame-2398", "pygame__pygame-2927", "pygame__pygame-702", "pygame__pygame-804",
    "pygame__pygame-515",
    "pygame__pygame-180",
    "pygame__pygame-242",
    "pygame__pygame-243",
    "pygame__pygame-93",
}
MULTILINGUAL_STYLE_TESTS = {
    "ultrajson__ultrajson-441",
    "ultrajson__ultrajson-426",
    "tskit-dev__tskit-637",
    "spglib__spglib-187",
    "spglib__spglib-195",
    "scipy__scipy-4143",
    "scipy__scipy-1269",
    "scipy__scipy-8822",
    "scipy__scipy-12562",
    "scipy__scipy-12703",
    "scipy__scipy-13095",
    "scipy__scipy-14327",
    "python-pillow__pillow-574",
    "python-pillow__pillow-2634",
    "python-pillow__pillow-5274",
    "python-pillow__pillow-5408",
    "python-pillow__pillow-5613",
    "python-pillow__pillow-5633",
    "python-pillow__pillow-6874",
    "python-pillow__pillow-7257",
    "pygobject__pycairo-42",
    "pygobject__pycairo-9",
    "pygobject__pycairo-57",
    "pygobject__pycairo-50",
    "pygobject__pycairo-48",
    "astrofrog__fast-histogram-52",
    "astrofrog__fast-histogram-21",
    "bcdev__jpy-52",
    "bcdev__jpy-54",
    "cheetahtemplate3__cheetah3-26",
    "ghaering__pysqlite-33",
    "numpy__numpy-16351",
    "numpy__numpy-16276",
    "numpy__numpy-15164",
    "numpy__numpy-14585",
    "numpy__numpy-14393",
    "numpy__numpy-14240",
    "numpy__numpy-12805",
    "numpy__numpy-12814",
    "numpy__numpy-11684",
    "numpy__numpy-1523",
    "pygame__pygame-2398",
    "pygame__pygame-2927",
    "pygame__pygame-702",
    "pygame__pygame-804",
    "pygame__pygame-515",
    "pygame__pygame-180",
    "pygame__pygame-242",
    "pygame__pygame-243",
    "pygame__pygame-93",
}
GUARDED_MULTILINGUAL_SETUP = {
    "ultrajson__ultrajson-441",
    "ultrajson__ultrajson-426",
    "tskit-dev__tskit-637",
    "spglib__spglib-187",
    "spglib__spglib-195",
    "scipy__scipy-4143",
    "scipy__scipy-1269",
    "scipy__scipy-8822",
    "scipy__scipy-12562",
    "scipy__scipy-12703",
    "scipy__scipy-13095",
    "scipy__scipy-14327",
    "python-pillow__pillow-574",
    "python-pillow__pillow-2634",
    "python-pillow__pillow-5274",
    "python-pillow__pillow-5408",
    "python-pillow__pillow-5613",
    "python-pillow__pillow-5633",
    "python-pillow__pillow-6874",
    "python-pillow__pillow-7257",
    "pygobject__pycairo-42",
    "pygobject__pycairo-9",
    "pygobject__pycairo-57",
    "pygobject__pycairo-50",
    "pygobject__pycairo-48",
    "numpy__numpy-16351", "numpy__numpy-16276", "numpy__numpy-15164", "numpy__numpy-14585",
    "numpy__numpy-14393",
    "numpy__numpy-14240",
    "numpy__numpy-12805",
    "numpy__numpy-12814",
    "numpy__numpy-11684",
    "numpy__numpy-1523",
    "pygame__pygame-2398",
    "pygame__pygame-2927",
    "pygame__pygame-702",
    "pygame__pygame-804",
    "pygame__pygame-515",
    "pygame__pygame-180",
    "pygame__pygame-242",
    "pygame__pygame-243",
    "pygame__pygame-93",
}
DIRECT_TEST_TRACKED_FILES = {
    "python-pillow__pillow-574": {"Tests/run.py", "Tests/tester.py"},
    "pygame__pygame-180": {"test/test_utils/unittest.py"},
    "pygame__pygame-242": {"test/test_utils/unittest.py"},
    "pygame__pygame-243": {"test/test_utils/unittest.py"},
    "pygame__pygame-93": {"test/test_utils/unittest.py"},
}
DIRECT_TEST_BUILDS = {
    "ultrajson__ultrajson-441": "python setup.py build_ext -i --force",
    "ultrajson__ultrajson-426": "python setup.py build_ext -i --force",
    "tskit-dev__tskit-637": "(cd python && python setup.py build_ext --inplace)",
    "spglib__spglib-187": (
        "(cmake -S test -B build -DFETCHCONTENT_SOURCE_DIR_GOOGLETEST=/opt/googletest && "
        "cmake --build build --target test_magnetic_symmetry --parallel 2)"
    ),
    "spglib__spglib-195": (
        "(cmake -S test -B build -DFETCHCONTENT_SOURCE_DIR_GOOGLETEST=/opt/googletest && "
        "cmake --build build --target test_magnetic_symmetry --parallel 2)"
    ),
    "scipy__scipy-4143": "python setup.py build_ext --inplace -j 4",
    "scipy__scipy-1269": SCIPY_1269_BUILD,
    "scipy__scipy-8822": "python setup.py build_ext --inplace -j 4",
    "scipy__scipy-12562": "python setup.py build_ext --inplace -j 4",
    "scipy__scipy-12703": "python setup.py build_ext --inplace -j 4",
    "scipy__scipy-13095": "python setup.py build_ext --inplace -j 4",
    "scipy__scipy-14327": "python setup.py build_ext --inplace -j 4",
    "python-pillow__pillow-574": "(git apply /opt/pillow-native-tester.patch && python setup.py build_ext --inplace --force)",
    "python-pillow__pillow-2634": "python setup.py build_ext --inplace --force",
    "python-pillow__pillow-5274": "python setup.py build_ext --inplace --force",
    "python-pillow__pillow-5408": "python setup.py build_ext --inplace --force",
    "python-pillow__pillow-5613": "python setup.py build_ext --inplace --force",
    "python-pillow__pillow-5633": "python setup.py build_ext --inplace --force",
    "python-pillow__pillow-6874": "python setup.py build_ext --inplace --force",
    "python-pillow__pillow-7257": "python setup.py build_ext --inplace --force",
    "pygobject__pycairo-42": "python setup.py build_ext --inplace --force",
    "pygobject__pycairo-9": "python setup.py build_ext --inplace --force",
    "pygobject__pycairo-11": "python setup.py build_ext --inplace --force",
    "pygobject__pycairo-57": "python setup.py build_ext --inplace --force",
    "pygobject__pycairo-50": "python setup.py build_ext --inplace --force",
    "pygobject__pycairo-48": "python setup.py build_ext --inplace --force",
    "pygame__pygame-180": (
        "(sed -i 's/types.UnboundMethodType/types.FunctionType/; "
        "s/stream=sys.stderr, descriptions=1/stream=sys.stderr, descriptions=0/' test/test_utils/unittest.py &&\n"
        "    python setup.py build --build-lib /testbed/build/local --build-temp /testbed/build/temp --force &&\n"
        "    cp lib/freesansbold.ttf /testbed/build/local/pygame/freesansbold.ttf)"
    ),
    "pygame__pygame-515": (
        "(python setup.py build --build-lib /testbed/build/local --build-temp /testbed/build/temp --force &&\n"
        "    cp src_py/freesansbold.ttf /testbed/build/local/pygame/freesansbold.ttf)"
    ),
    "pygame__pygame-804": (
        "(python setup.py build --build-lib /testbed/build/local --build-temp /testbed/build/temp --force &&\n"
        "    cp src_py/freesansbold.ttf /testbed/build/local/pygame/freesansbold.ttf)"
    ),
    "pygame__pygame-2398": "python setup.py build --build-lib /testbed/build/local --build-temp /testbed/build/temp --force",
    "pygame__pygame-2927": "python setup.py build --build-lib /testbed/build/local --build-temp /testbed/build/temp --force",
    "pygame__pygame-702": (
        "(python setup.py build --build-lib /testbed/build/local --build-temp /testbed/build/temp --force &&\n"
        "    cp src_py/freesansbold.ttf /testbed/build/local/pygame/freesansbold.ttf)"
    ),
    "astrofrog__fast-histogram-52": FAST_HISTOGRAM_BUILD,
    "astrofrog__fast-histogram-21": FAST_HISTOGRAM_BUILD,
    "bcdev__jpy-52": f"({JPY_MAVEN_BUILD})",
    "bcdev__jpy-54": f"({JPY_MAVEN_BUILD})",
    "bcdev__jpy-64": f"({JPY_MAVEN_BUILD.replace('python2.7', 'python3')})",
    "ghaering__pysqlite-33": PYSQLITE_BUILD,
    "mseifert04__iteration_utilities-157": "python setup.py build_ext --inplace --force",
    "mseifert04__iteration_utilities-176": "python setup.py build_ext --inplace --force",
    "mseifert04__iteration_utilities-192": "python setup.py build_ext --inplace --force",
    "mseifert04__iteration_utilities-198": "python setup.py build_ext --inplace --force",
    "mseifert04__iteration_utilities-200": "python setup.py build_ext --inplace --force",
    "sergey-dryabzhinsky__python-zstd-26": "python setup.py build_ext --inplace --force",
    "sergey-dryabzhinsky__python-zstd-96": "python setup.py build_ext --inplace --force",
    "numpy__numpy-1523": (
        "(sed -i '5i from distutils.errors import DistutilsExecError' numpy/distutils/ccompiler.py &&\n"
        "    python2.7 setup.py build_ext -i --force &&\n"
        "    git checkout @BASE@ -- numpy/distutils/ccompiler.py)"
    ),
}
DIRECT_TEST_OUTPUT_FILTERS = {
    # Remove only xdist's worker prefix; preserve each actual pytest result.
    "scipy__scipy-8822": r"sed -E 's/^\[gw[0-9]+\] //'",
    "mseifert04__iteration_utilities-157": r"sed -E 's/ <- [^ ]+ (PASSED|FAILED|ERROR|SKIPPED)/ \1/'",
    "mseifert04__iteration_utilities-176": r"sed -E 's/ <- [^ ]+ (PASSED|FAILED|ERROR|SKIPPED)/ \1/'",
    "mseifert04__iteration_utilities-192": r"sed -E 's/ <- [^ ]+ (PASSED|FAILED|ERROR|SKIPPED)/ \1/'",
    "mseifert04__iteration_utilities-198": r"sed -E 's/ <- [^ ]+ (PASSED|FAILED|ERROR|SKIPPED)/ \1/'",
    "mseifert04__iteration_utilities-200": r"sed -E 's/ <- [^ ]+ (PASSED|FAILED|ERROR|SKIPPED)/ \1/'",
}
DIRECT_TEST_COMMANDS = {
    "ultrajson__ultrajson-441": " \\\n    ".join((
        "python -m pytest -c /dev/null --rootdir=/testbed -p no:cacheprovider -vv --color=no -o console_output_style=classic",
        "tests/test_ujson.py::test_encode_dict_conversion",
        "tests/test_ujson.py::test_encode_list_conversion",
        "tests/test_ujson.py::test_decode_from_unicode",
        "tests/test_ujson.py::test_encode_indent",
    )),
    "ultrajson__ultrajson-426": "python -m pytest -c /dev/null --rootdir=/testbed -p no:cacheprovider -vv --color=no -o console_output_style=classic",
    "tskit-dev__tskit-637": "python -m pytest -c /dev/null --rootdir=/testbed -p no:cacheprovider -vv --color=no -o console_output_style=classic",
    "spglib__spglib-187": r"""ulimit -c 0
rc=0
for t in \
    test_magnetic_symmetry.test_spg_get_magnetic_symmetry_from_database \
    test_magnetic_symmetry.test_spg_get_magnetic_spacegroup_type \
    test_magnetic_symmetry.test_spg_get_magnetic_dataset_type4 \
    test_magnetic_symmetry.test_spg_get_symmetry_with_tensors_rough_symprec; do
    /testbed/build/test_magnetic_symmetry --gtest_filter="$t" 2>&1 || {
        rc=$?
        printf '[  FAILED  ] %s (0 ms)\n' "$t"
    }
done
exit "$rc" """,
    "spglib__spglib-195": r"""ulimit -c 0
rc=0
for t in \
    test_magnetic_symmetry.test_spg_get_magnetic_symmetry_from_database \
    test_magnetic_symmetry.test_spg_get_magnetic_spacegroup_type \
    test_magnetic_symmetry.test_spg_get_magnetic_dataset_type4 \
    test_magnetic_symmetry.test_spg_get_symmetry_with_tensors_rough_mag_symprec; do
    /testbed/build/test_magnetic_symmetry --gtest_filter="$t" 2>&1 || {
        rc=$?
        printf '[  FAILED  ] %s (0 ms)\n' "$t"
    }
done
exit "$rc" """,
    "scipy__scipy-4143": "python -m pytest --forked -vv --color=no -o console_output_style=classic",
    "scipy__scipy-1269": "cd build/py3k && python -m pytest --forked -vv --color=no -o console_output_style=classic",
    "scipy__scipy-8822": "python -m pytest -n 1 -vv --color=no -o console_output_style=classic",
    "scipy__scipy-12562": "python -m pytest --forked -vv --color=no -o console_output_style=classic",
    "scipy__scipy-12703": "python -m pytest -vv --color=no -o console_output_style=classic",
    "scipy__scipy-13095": "python -m pytest -vv --color=no -o console_output_style=classic -W ignore::DeprecationWarning",
    "scipy__scipy-14327": "python -m pytest --forked -vv --color=no -o console_output_style=classic",
    "python-pillow__pillow-574": " \\\n    ".join((
        "python Tests/run.py",
        "Tests/test_image_convert.py::test_default", "Tests/test_image_convert.py::test_8bit",
        "Tests/test_image_quantize.py::test_octree_quantize", "Tests/test_image_convert.py::test_rgba_p",
        "Tests/test_image_convert.py::test_trns_p", "Tests/test_image_convert.py::test_trns_l",
        "Tests/test_image_convert.py::test_trns_RGB", "Tests/test_image_quantize.py::test_rgba_quantize",
    )),
    "python-pillow__pillow-2634": r"""rc=0
for t in \
    Tests.test_imagefont.TestImageFont.test_default_font \
    Tests.test_file_png.TestFilePng.test_sanity \
    Tests.test_font_leaks.TestTTypeFontLeak.test_leak \
    Tests.test_font_leaks.TestDefaultFontLeak.test_leak; do
    python -m unittest -v "$t" 2>&1 || rc=$?
done
exit "$rc" """,
    "python-pillow__pillow-5274": "python -m pytest --forked -vv --color=no -o console_output_style=classic",
    "python-pillow__pillow-5408": "python -m pytest -vv --color=no -o console_output_style=classic",
    "python-pillow__pillow-5613": "python -m pytest -vv --color=no -o console_output_style=classic",
    "python-pillow__pillow-5633": "python -m pytest -vv --color=no -o console_output_style=classic",
    "python-pillow__pillow-6874": "python -m pytest -vv --color=no -o console_output_style=classic",
    "python-pillow__pillow-7257": "python -m pytest -vv --color=no -o console_output_style=classic",
    "pygobject__pycairo-42": "python -m pytest -vv --color=no",
    "pygobject__pycairo-9": "python -m pytest --forked -vv --color=no",
    "pygobject__pycairo-11": "PYTHONMALLOC=debug python -m pytest --forked -vv --color=no",
    "pygobject__pycairo-57": "python -m pytest --forked -vv --color=no",
    "pygobject__pycairo-50": "python -m pytest --forked -vv --color=no",
    "pygobject__pycairo-48": "python -m pytest -vv --color=no",
    "pygame__pygame-93": " \\\n    ".join((
        "python -m test.test_utils.unittest -v",
        "test.surface_test.SurfaceTypeTest.test_copy",
        "test.surface_test.SurfaceTypeTest.test_get_bytesize",
        "test.surface_test.SurfaceTypeTest.test_get_rect",
        "test.surface_test.SurfaceBlendTest.test_blit_blend_big_rect 2>&1",
    )),
    "pygame__pygame-243": " \\\n    ".join((
        "python -m test.test_utils.unittest -v",
        "test.freetype_test.FreeTypeFontTest.test_freetype_Font_get_rect",
        "test.freetype_test.FreeTypeFontTest.test_freetype_Font_render_mono",
        "test.freetype_test.FreeTypeFontTest.test_issue_242",
        "test.freetype_test.FreeTypeFontTest.test_issue_243 2>&1",
    )),
    "pygame__pygame-242": " \\\n    ".join((
        "python -m test.test_utils.unittest -v",
        "test.freetype_test.FreeTypeFontTest.test_freetype_Font_get_rect",
        "test.freetype_test.FreeTypeFontTest.test_freetype_Font_style",
        "test.freetype_test.FreeTypeFontTest.test_freetype_Font_render_mono",
        "test.freetype_test.FreeTypeFontTest.test_issue_242 2>&1",
    )),
    "pygame__pygame-180": " \\\n    ".join((
        "python -m test.test_utils.unittest -v",
        "test.surface_test.SurfaceTypeTest.test_copy",
        "test.surface_test.SurfaceTypeTest.test_get_bytesize",
        "test.surface_test.SurfaceTypeTest.test_get_rect",
        "test.surface_test.SurfaceTypeTest.test_get_bounding_rect 2>&1 | tee /tmp/pygame-180-tests.log",
    )) + r"""
test_status=${PIPESTATUS[0]}
if [[ "$test_status" -eq 134 || "$test_status" -eq 139 ]] &&
    grep -Fq 'test_get_bounding_rect (test.surface_test.SurfaceTypeTest) ... ' /tmp/pygame-180-tests.log; then
    printf '\n%s\n' 'test_get_bounding_rect (test.surface_test.SurfaceTypeTest) ... ERROR'
fi
exit "$test_status"
""",
    "pygame__pygame-515": " \\\n    ".join((
        "xvfb-run -a python -c 'import unittest; unittest.main(module=None, testRunner=unittest.TextTestRunner(verbosity=2, descriptions=False))'",
        "test.draw_test.DrawPolygonTest.test_draw_square",
        "test.draw_test.DrawPolygonTest.test_draw_diamond",
        "test.draw_test.DrawPolygonTest.test_draw_symetric_cross",
        "test.draw_test.DrawPolygonTest.test_illumine_shape 2>&1",
    )),
    "pygame__pygame-804": " \\\n    ".join((
        "xvfb-run -a python -c 'import unittest; unittest.main(module=None, testRunner=unittest.TextTestRunner(verbosity=2, descriptions=False))'",
        "test.event_test.EventModuleTest.test_get",
        "test.event_test.EventModuleTest.test_peek",
        "test.event_test.EventModuleTest.test_get_type",
        "test.event_test.EventModuleTest.test_peek_empty 2>&1",
    )),
    "pygame__pygame-702": " \\\n    ".join((
        "xvfb-run -a python -c 'import unittest; unittest.main(module=None, testRunner=unittest.TextTestRunner(verbosity=2, descriptions=False))'",
        "test.freetype_test.FreeTypeFontTest.test_freetype_Font_size",
        "test.freetype_test.FreeTypeFontTest.test_freetype_Font_scalable",
        "test.freetype_test.FreeTypeFontTest.test_freetype_Font_fixed_width",
        "test.freetype_test.FreeTypeFontTest.test_issue_565 2>&1",
    )),
    "pygame__pygame-2927": " \\\n    ".join((
        "python -c 'import unittest; unittest.main(module=None, testRunner=unittest.TextTestRunner(verbosity=2, descriptions=False))'",
        "test.draw_test.DrawRectTest.test_rect__fill",
        "test.draw_test.DrawRectTest.test_rect__one_pixel_lines",
        "test.draw_test.DrawRectTest.test_rect__args_without_width",
        "test.draw_test.DrawRectTest.test_rect__draw_line_width 2>&1",
    )),
    "pygame__pygame-2398": " \\\n    ".join((
        "python -c 'import unittest; unittest.main(module=None, testRunner=unittest.TextTestRunner(verbosity=2, descriptions=False))'",
        "test.event_test.EventModuleTest.test_post_large_user_event",
        "test.event_test.EventModuleTest.test_get_type",
        "test.event_test.EventModuleTest.test_post_blocked",
        "test.time_test.TimeModuleTest.test_set_timer 2>&1",
    )),
    "astrofrog__fast-histogram-52": PYTEST_COMMAND,
    "astrofrog__fast-histogram-21": PYTEST_COMMAND + " -p no:warnings --hypothesis-show-statistics",
    "bcdev__jpy-52": JPY_UNITTEST_COMMAND,
    "bcdev__jpy-54": JPY_UNITTEST_COMMAND,
    "bcdev__jpy-64": JPY_UNITTEST_COMMAND.replace("python2.7", "python3"),
    "mseifert04__iteration_utilities-157": "python -c 'import pytest, sys; str(pytest.raises(ValueError, int, \"x\")); sys.exit(pytest.main(sys.argv[1:]))' -v --color=no",
    "mseifert04__iteration_utilities-176": "python -c 'import pytest, sys; str(pytest.raises(ValueError, int, \"x\")); sys.exit(pytest.main(sys.argv[1:]))' -v --color=no",
    "mseifert04__iteration_utilities-192": "python -c 'import pytest, sys; str(pytest.raises(ValueError, int, \"x\")); sys.exit(pytest.main(sys.argv[1:]))' -v --color=no",
    "mseifert04__iteration_utilities-198": "python -c 'import pytest, sys; str(pytest.raises(ValueError, int, \"x\")); sys.exit(pytest.main(sys.argv[1:]))' -v --color=no",
    "mseifert04__iteration_utilities-200": "python -c 'import _pytest._code, pytest, sys; sys.exit(pytest.main(sys.argv[1:]))' -v --color=no",
    "sergey-dryabzhinsky__python-zstd-26": (
        "python -m unittest -v "
        "tests.test_compress.TestZSTD.test_compression_default_level "
        "tests.test_compress.TestZSTD.test_compression_default_level_zero "
        "tests.test_compress.TestZSTD.test_compression_default_level_default "
        "tests.test_compress.TestZSTD.test_compression_negative_level "
        "tests.test_compress.TestZSTD.test_compression_negative_level_notdefault 2>&1"
    ),
    "sergey-dryabzhinsky__python-zstd-96": (
        "python -m unittest -v "
        "tests.test_compress.TestZstdCompress.test_compression_empty_string "
        "tests.test_compress.TestZstdCompress.test_compression_level20 "
        "tests.test_compress.TestZstdCompress.test_compression_default_level "
        "tests.test_compress.TestZstdCompress.test_compression_multiple_blocks 2>&1"
    ),
    "cheetahtemplate3__cheetah3-26": (
        "./buildandrun --clean -- Cheetah/Tests/SyntaxAndOutput.py -v "
        "GetVar.test1 GetVar.test2 GetVar.test6 2>&1"
    ),
    "ghaering__pysqlite-33": " \\\n    ".join((
        "python2.7 -m unittest -v",
        "pysqlite2.test.hooks.CollationTests.CheckCreateCollationNotCallable",
        "pysqlite2.test.hooks.ProgressTests.CheckProgressHandlerUsed",
        "pysqlite2.test.hooks.ProgressTests.CheckCancelOperation",
        "pysqlite2.test.hooks.LimitTests.CheckGetLimit",
        "pysqlite2.test.hooks.LimitTests.CheckSetLimit 2>&1",
    )),
    "numpy__numpy-16351": (
        "python3.8-dbg runtests.py -j 4 -t numpy/core/tests/test_multiarray.py::TestCreation::test_zeros "
        "-- -vv --color=no -o console_output_style=classic 2>&1 && "
        "python3.8-dbg runtests.py -j 4 -t numpy/core/tests/test_multiarray.py::TestCreation::test_malloc_fails "
        "-- -vv --color=no -o console_output_style=classic -R 3:3 2>&1 | "
        """awk '$2 == "LEAKED" { print "FAILED " $1; leaked = 1; next } { print } END { exit leaked }'"""
    ),
    "numpy__numpy-16276": NUMPY_RUNTESTS_COMMAND,
    "numpy__numpy-15164": NUMPY_RUNTESTS_COMMAND,
    "numpy__numpy-14585": "ulimit -c 0 && " + NUMPY_RUNTESTS_COMMAND.replace("-- -vv", "-- --forked -vv"),
    "numpy__numpy-14393": NUMPY_RUNTESTS_COMMAND,
    "numpy__numpy-14240": NUMPY_RUNTESTS_COMMAND,
    "numpy__numpy-12805": NUMPY_RUNTESTS_SLOW_COMMAND,
    "numpy__numpy-11684": NUMPY_RUNTESTS_SLOW_COMMAND,
    "numpy__numpy-1523": " \\\n    ".join((
        "python2.7 -m nose -v",
        "numpy/core/tests/test_multiarray.py:TestChoose.test_basic",
        "numpy/core/tests/test_multiarray.py:TestChoose.test_broadcast1",
        "numpy/core/tests/test_multiarray.py:TestChoose.test_broadcast2 2>&1",
    )),
    "numpy__numpy-12814": "ulimit -c 0 && " + NUMPY_RUNTESTS_SLOW_COMMAND.replace("-- -vv", "-- --forked -vv"),
}
DIRECT_TEST_BUILDS["pygame__pygame-242"] = DIRECT_TEST_BUILDS["pygame__pygame-180"]
DIRECT_TEST_BUILDS["pygame__pygame-243"] = DIRECT_TEST_BUILDS["pygame__pygame-180"]
DIRECT_TEST_BUILDS["pygame__pygame-93"] = DIRECT_TEST_BUILDS["pygame__pygame-180"]
DIRECT_TEST_FIXTURES = {}


# Default build commands for each upstream project.
BUILD_BY_PROJECT = {
    "astrofrog__fast-histogram": f"""
build_project() {{
    {FAST_HISTOGRAM_BUILD}
}}

""",
    "bcdev__jpy": f"""
build_project() {{
    {JPY_BUILD}
}}

""",
    "cheetahtemplate3__cheetah3": r"""
build_project() {
    python setup.py build_ext --inplace
}

""",
    "ghaering__pysqlite": r"""
build_project() {
    python2.7 setup.py build_ext --force build_py --force
}

""",
    "numpy__numpy": r"""
build_project() {
    python3.8-dbg setup.py build_ext -i --force
}

""",
    "pygame__pygame": r"""
build_project() {
    bash -c 'python setup.py build --build-lib /testbed/build/local --build-temp /testbed/build/temp --force > /tmp/pygame-build-buffer.raw.log 2>&1; rc=$?; cat /tmp/pygame-build-buffer.raw.log; exit "$rc"' && cp lib/freesansbold.ttf /testbed/build/local/pygame/freesansbold.ttf
}

""",
    "pygobject__pycairo": r"""
build_project() {
    python setup.py build_ext --inplace --force
}

""",
    "python-pillow__pillow": r"""
build_project() {
    python setup.py build_ext -i --force
}

""",
    "scipy__scipy": r"""
build_project() {
    python3.8 setup.py build_ext -i
}

""",
    "spglib__spglib": r"""
build_project() {
    cmake -S test -B build -DFETCHCONTENT_SOURCE_DIR_GOOGLETEST=/opt/googletest && cmake --build build --target test_magnetic_symmetry --parallel 2
}

""",
    "tskit-dev__tskit": r"""
build_project() {
    (cd python && python setup.py build_ext --inplace)
}

""",
    "ultrajson__ultrajson": r"""
build_project() {
    python setup.py build_ext -i --force
}

""",
}


PYGAME_BUILD_WITH_SRC_FONT = r"""
build_project() {
    bash -c 'python setup.py build --build-lib /testbed/build/local --build-temp /testbed/build/temp --force > /tmp/pygame-build-buffer.raw.log 2>&1; rc=$?; cat /tmp/pygame-build-buffer.raw.log; exit "$rc"' && cp src_py/freesansbold.ttf /testbed/build/local/pygame/freesansbold.ttf
}

"""


# Builds that differ from their project's default.
BUILD_OVERRIDES = {
    "pygame__pygame-702": PYGAME_BUILD_WITH_SRC_FONT,
    "scipy__scipy-13095": r"""
# Case-specific build and test functions sourced by run_evaluation.sh.

build_project() {
    python setup.py build_ext -i
}

""",
    "scipy__scipy-1269": r"""
build_project() {
    python3.8 setup.py build_ext -i || return $?
    # SciPy 0.10 converts Python sources into build/py3k. NumPy 1.17
    # no longer provides the historical lazy package loader.
    sed -i '/from numpy\._import_tools import PackageLoader/,/pkgload(verbose=SCIPY_IMPORT_VERBOSE,postpone=True)/d' \
        /testbed/build/py3k/scipy/__init__.py
}

""",
    "scipy__scipy-4143": r"""
build_project() {
    python3.6 setup.py build_ext -i
}

""",
    "scipy__scipy-14327": r"""
build_project() {
    touch scipy/signal/sigtoolsmodule.c && CFLAGS="-O0 -g -fsanitize=bounds -fno-sanitize-recover=bounds" LDFLAGS="-fsanitize=bounds" python setup.py build_ext -i
}

""",
}


# Commands executed inside run_project_tests for each instance.
TEST_COMMANDS = {
    "pygame__pygame-702": r"""    bash -c 'xvfb-run -a "$@"; rc=$?; exit "$rc"' -- python /benchmark/pytest_no_dump.py -c /dev/null --rootdir=/testbed -p no:cacheprovider -vv --color=no \
        'test/freetype_test.py::FreeTypeFontTest::test_freetype_Font_size' \
        'test/freetype_test.py::FreeTypeFontTest::test_freetype_Font_scalable' \
        'test/freetype_test.py::FreeTypeFontTest::test_freetype_Font_fixed_width' \
        'test/freetype_test.py::FreeTypeFontTest::test_issue_565'
}
""",
    "pygame__pygame-242": r"""    bash -c 'xvfb-run -a "$@"; rc=$?; exit "$rc"' -- python /benchmark/legacy_unittest090.py \
        'test/freetype_test.py::FreeTypeFontTest::test_freetype_Font_get_rect' \
        'test/freetype_test.py::FreeTypeFontTest::test_freetype_Font_style' \
        'test/freetype_test.py::FreeTypeFontTest::test_freetype_Font_render_mono' \
        'test/freetype_test.py::FreeTypeFontTest::test_issue_242'
}
""",
    "pygame__pygame-243": r"""    bash -c 'xvfb-run -a "$@"; rc=$?; exit "$rc"' -- python /benchmark/legacy_unittest091.py \
        'test/freetype_test.py::FreeTypeFontTest::test_freetype_Font_get_rect' \
        'test/freetype_test.py::FreeTypeFontTest::test_freetype_Font_render_mono' \
        'test/freetype_test.py::FreeTypeFontTest::test_issue_242' \
        'test/freetype_test.py::FreeTypeFontTest::test_issue_243'
}
""",
    "pygame__pygame-93": r"""    python /benchmark/legacy_unittest094.py \
        'test/surface_test.py::SurfaceTypeTest::test_copy' \
        'test/surface_test.py::SurfaceTypeTest::test_get_bytesize' \
        'test/surface_test.py::SurfaceTypeTest::test_get_rect' \
        'test/surface_test.py::SurfaceBlendTest::test_blit_blend_big_rect'
}
""",
    "pygobject__pycairo-50": r"""    python /benchmark/pytest_no_dump.py -vv \
        'tests/test_surface.py::test_surface_get_device_scale' \
        'tests/test_surface.py::test_surface_get_content' \
        'tests/test_surface.py::test_surface_get_format' \
        'tests/test_surface.py::test_surface_set_device_scale'
}
""",
    "pygobject__pycairo-48": r"""    python /benchmark/pytest_no_dump.py -vv \
        'tests/test_pattern.py::test_raster_source' \
        'tests/test_pattern.py::test_cmp_hash' \
        'tests/test_pattern.py::test_get_extend' \
        'tests/test_pattern.py::test_get_filter'
}
""",
    "pygobject__pycairo-57": r"""    python /benchmark/pytest_no_dump.py -vv \
        'tests/test_device.py::test_get_device' \
        'tests/test_surface.py::test_script_surface' \
        'tests/test_surface.py::test_script_surface_create_for_target' \
        'tests/test_surface.py::test_script_device_device_ref'
}
""",
    "pygobject__pycairo-9": r"""    python /benchmark/pytest_no_dump.py -vv \
        'tests/test_api.py::test_context' \
        'tests/test_api.py::test_error' \
        'tests/test_api.py::test_pattern' \
        'tests/test_api.py::test_matrix'
}
""",
    "pygobject__pycairo-42": r"""    python /benchmark/pytest_no_dump.py -vv \
        'tests/test_surface.py::test_surface_get_content' \
        'tests/test_surface.py::test_surface_get_format' \
        'tests/test_surface.py::test_image_surface_png_obj_roundtrip' \
        'tests/test_surface.py::test_image_surface_get_data_refcount'
}
""",
    "python-pillow__pillow-7257": r"""    python /benchmark/pytest_no_dump.py -c /dev/null --rootdir=/testbed -p no:cacheprovider -vv --color=no \
        'Tests/test_imagedraw.py::test_sanity' \
        'Tests/test_imagefont.py::test_font_properties[Layout.BASIC]' \
        'Tests/test_imagedraw.py::test_point_I16' \
        'Tests/test_imagefont.py::test_I16[Layout.BASIC]'
}
""",
    "python-pillow__pillow-6874": r"""    python /benchmark/pytest_no_dump.py -c /dev/null --rootdir=/testbed -p no:cacheprovider -vv --color=no \
        'Tests/test_box_blur.py::test_radius_0' \
        'Tests/test_box_blur.py::test_radius_1' \
        'Tests/test_image_filter.py::test_invalid_box_blur_filter'
}
""",
    "python-pillow__pillow-5633": r"""    python /benchmark/pytest_no_dump.py -c /dev/null --rootdir=/testbed -p no:cacheprovider -vv --color=no \
        'Tests/test_image.py::TestImage::test_fp_name' \
        'Tests/test_image.py::TestImage::test_tempfile' \
        'Tests/test_image.py::TestImage::test_pathlib'
}
""",
    "python-pillow__pillow-5613": r"""    python /benchmark/pytest_no_dump.py -c /dev/null --rootdir=/testbed -p no:cacheprovider -vv --color=no \
        'Tests/test_file_psd.py::test_sanity' \
        'Tests/test_file_psd.py::test_eoferror' \
        'Tests/test_file_psd.py::test_n_frames'
}
""",
    "python-pillow__pillow-5408": r"""    python /benchmark/pytest_no_dump.py -c /dev/null --rootdir=/testbed -p no:cacheprovider -vv --color=no \
        'Tests/test_file_jpeg.py::TestFileJpeg::test_sanity' \
        'Tests/test_file_jpeg.py::TestFileJpeg::test_cmyk' \
        'Tests/test_file_jpeg.py::TestFileJpeg::test_adobe_transform'
}
""",
    "python-pillow__pillow-5274": r"""    python /benchmark/pytest_case060_isolated.py -c /dev/null --rootdir=/testbed -p no:cacheprovider -vv --color=no \
        'Tests/test_image.py::TestImage::test_linear_gradient_wrong_mode' \
        'Tests/test_image.py::TestImage::test_radial_gradient_wrong_mode' \
        'Tests/test_image.py::TestImage::test_linear_gradient' \
        'Tests/test_image.py::TestImage::test_radial_gradient'
}
""",
    "python-pillow__pillow-2634": r"""    python /benchmark/unittest_case066_isolated.py \
        'Tests/test_imagefont.py::TestImageFont::test_default_font' \
        'Tests/test_file_png.py::TestFilePng::test_sanity' \
        'Tests/test_font_leaks.py::TestTTypeFontLeak::test_leak' \
        'Tests/test_font_leaks.py::TestDefaultFontLeak::test_leak'
}
""",
    "python-pillow__pillow-574": r"""    python /benchmark/tester_case068_isolated.py \
        'Tests/test_image_convert.py::test_default' \
        'Tests/test_image_convert.py::test_8bit' \
        'Tests/test_image_quantize.py::test_octree_quantize' \
        'Tests/test_image_convert.py::test_rgba_p' \
        'Tests/test_image_convert.py::test_trns_p' \
        'Tests/test_image_convert.py::test_trns_l' \
        'Tests/test_image_convert.py::test_trns_RGB' \
        'Tests/test_image_quantize.py::test_rgba_quantize'
}
""",
    "scipy__scipy-13095": r"""    python -m pytest -vv -W ignore::DeprecationWarning \
        scipy/ndimage/tests/test_interpolation.py
}
""",
    "scipy__scipy-8822": r"""    python3.8 -m pytest -vv \
        'scipy/integrate/tests/test_integrate.py::test_odeint_trivial_time' \
        'scipy/integrate/tests/test_integrate.py::test_odeint_bad_shapes' \
        'scipy/integrate/tests/test_integrate.py::test_repeated_t_values'
}
""",
    "scipy__scipy-1269": r"""    cd /testbed/build/py3k || return $?
    python3.8 -m pytest -vv \
        'scipy/ndimage/tests/test_regression.py::test_byte_order_median' \
        'scipy/ndimage/tests/test_regression.py::test_zoom_output_shape' \
        'scipy/ndimage/tests/test_regression.py::test_ticket_742'
}
""",
    "scipy__scipy-12562": r"""    python3.8 -m pytest -c /dev/null -vv \
        'scipy/interpolate/tests/test_fitpack.py::test_dblint' \
        'scipy/interpolate/tests/test_fitpack.py::test_splev_der_k' \
        'scipy/interpolate/tests/test_fitpack.py::test_splprep_segfault'
}
""",
    "scipy__scipy-12703": r"""    python3.8 -m pytest -c /dev/null -vv \
        'scipy/signal/tests/test_bsplines.py::TestBSplines::test_spline_filter' \
        'scipy/signal/tests/test_bsplines.py::TestBSplines::test_bspline' \
        'scipy/signal/tests/test_bsplines.py::test_sepfir2d_invalid_filter'
}
""",
    "scipy__scipy-4143": r"""    python3.6 -m pytest -c /dev/null -vv \
        'scipy/ndimage/tests/test_ndimage.py::TestNdimage::test_map_coordinates01' \
        'scipy/ndimage/tests/test_ndimage.py::TestNdimage::test_map_coordinates02' \
        'scipy/ndimage/tests/test_ndimage.py::TestNdimage::test_map_coordinates_large_data'
}
""",
    "scipy__scipy-14327": r"""    UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1 python /benchmark/pytest_case048_isolated.py \
        'scipy/signal/tests/test_signaltools.py::TestMedFilt::test_basic' \
        'scipy/signal/tests/test_signaltools.py::TestMedFilt::test_none' \
        'scipy/signal/tests/test_signaltools.py::TestMedFilt::test_invalid_dtypes[float16]'
}
""",
    "spglib__spglib-195": r"""    python /benchmark/native_gtest_runner.py --binary /testbed/build/test_magnetic_symmetry \
        'test/test_magnetic_symmetry.cpp::test_magnetic_symmetry.test_spg_get_magnetic_symmetry_from_database' \
        'test/test_magnetic_symmetry.cpp::test_magnetic_symmetry.test_spg_get_magnetic_spacegroup_type' \
        'test/test_magnetic_symmetry.cpp::test_magnetic_symmetry.test_spg_get_magnetic_dataset_type4' \
        'test/test_magnetic_symmetry.cpp::test_magnetic_symmetry.test_spg_get_symmetry_with_tensors_rough_mag_symprec'
}
""",
    "spglib__spglib-187": r"""    python /benchmark/native_gtest_runner.py --binary /testbed/build/test_magnetic_symmetry \
        'test/test_magnetic_symmetry.cpp::test_magnetic_symmetry.test_spg_get_magnetic_symmetry_from_database' \
        'test/test_magnetic_symmetry.cpp::test_magnetic_symmetry.test_spg_get_magnetic_spacegroup_type' \
        'test/test_magnetic_symmetry.cpp::test_magnetic_symmetry.test_spg_get_magnetic_dataset_type4' \
        'test/test_magnetic_symmetry.cpp::test_magnetic_symmetry.test_spg_get_symmetry_with_tensors_rough_symprec'
}
""",
    "tskit-dev__tskit-637": r"""    python /benchmark/pytest_no_dump.py -c /dev/null --rootdir=/testbed -p no:cacheprovider -vv \
        'python/tests/test_highlevel.py::TestTree::test_newick' \
        'python/tests/test_lowlevel.py::TestTree::test_newick_precision' \
        'python/tests/test_highlevel.py::TestTree::test_newick_large_times' \
        'python/tests/test_lowlevel.py::TestTree::test_newick_interface'
}
""",
    "ultrajson__ultrajson-426": r"""    python /benchmark/pytest_no_dump.py -c /dev/null --rootdir=/testbed -p no:cacheprovider -vv --color=no \
        'tests/test_ujson.py::test_encode_dict_conversion' \
        'tests/test_ujson.py::test_encode_list_conversion' \
        'tests/test_ujson.py::test_decode_from_unicode' \
        'tests/test_ujson.py::test_encode_indent'
}
""",
    "ultrajson__ultrajson-441": r"""    python /benchmark/pytest_no_dump.py -c /dev/null --rootdir=/testbed -p no:cacheprovider -vv --color=no \
        'tests/test_ujson.py::test_encode_dict_conversion' \
        'tests/test_ujson.py::test_encode_list_conversion' \
        'tests/test_ujson.py::test_decode_from_unicode' \
        'tests/test_ujson.py::test_encode_indent[{\n    "obj": 31337\n}]' \
        'tests/test_ujson.py::test_encode_indent[{}]' \
        'tests/test_ujson.py::test_encode_indent[[]]' \
        'tests/test_ujson.py::test_encode_indent[{\n    "a": {}\n}]' \
        'tests/test_ujson.py::test_encode_indent[[\n    []\n]]'
}
""",
}


# Files shared by every task of a project.
PROJECT_FIXTURES = {
    "astrofrog__fast-histogram": (
        "astrofrog__fast-histogram/format_test_log.py",
        "common/pytest_no_dump.py",
    ),
    "bcdev__jpy": (
        "bcdev__jpy/format_test_log.py",
        "bcdev__jpy/unittest_native_runner.py",
    ),
    "cheetahtemplate3__cheetah3": (
        "cheetahtemplate3__cheetah3/format_test_log.py",
        "common/pytest_no_dump.py",
    ),
    "ghaering__pysqlite": (
        "ghaering__pysqlite/format_test_log.py",
        "ghaering__pysqlite/pysqlite_unittest_nodes.py",
    ),
    "numpy__numpy": ("numpy__numpy/format_test_log.py",),
    "pygobject__pycairo": (
        "pygobject__pycairo/format_test_log.py",
        "common/pytest_no_dump.py",
    ),
    "spglib__spglib": (
        "common/pygame__pygame-180/format_test_log.py",
        "spglib__spglib/native_gtest_runner.py",
        "spglib__spglib/native_no_core.c",
    ),
    "tskit-dev__tskit": (
        "tskit-dev__tskit/format_test_log.py",
        "common/pytest_no_dump.py",
    ),
    "ultrajson__ultrajson": ("common/pytest_no_dump.py",),
}


# Additional files required by specific tasks.
INSTANCE_FIXTURES = {
    "pygame__pygame-702": (
        "pygame__pygame/format_test_log.py",
        "common/pytest_no_dump.py",
    ),
    "pygame__pygame-242": (
        "common/pygame__pygame-180/format_test_log.py",
        "pygame__pygame/legacy_unittest090.py",
    ),
    "pygame__pygame-243": (
        "common/pygame__pygame-180/format_test_log.py",
        "pygame__pygame/legacy_unittest091.py",
    ),
    "pygame__pygame-93": (
        "common/pygame__pygame-180/format_test_log.py",
        "pygame__pygame/legacy_unittest094.py",
    ),
    "python-pillow__pillow-7257": (
        "python-pillow__pillow/053/format_test_log.py",
        "common/pytest_no_dump.py",
    ),
    "python-pillow__pillow-6874": (
        "python-pillow__pillow/053/format_test_log.py",
        "common/pytest_no_dump.py",
    ),
    "python-pillow__pillow-5633": (
        "python-pillow__pillow/053/format_test_log.py",
        "common/pytest_no_dump.py",
    ),
    "python-pillow__pillow-5613": (
        "python-pillow__pillow/053/format_test_log.py",
        "common/pytest_no_dump.py",
    ),
    "python-pillow__pillow-5408": (
        "python-pillow__pillow/053/format_test_log.py",
        "common/pytest_no_dump.py",
    ),
    "python-pillow__pillow-5274": (
        "python-pillow__pillow/060/format_test_log.py",
        "python-pillow__pillow/pytest_case060_isolated.py",
        "common/pytest_no_dump.py",
    ),
    "python-pillow__pillow-2634": (
        "python-pillow__pillow/053/format_test_log.py",
        "python-pillow__pillow/unittest_case066_isolated.py",
    ),
    "python-pillow__pillow-574": (
        "python-pillow__pillow/053/format_test_log.py",
        "python-pillow__pillow/tester_case068_isolated.py",
    ),
    "scipy__scipy-13095": ("common/normalize_results.py",),
    "scipy__scipy-8822": ("scipy__scipy/format_test_log.py",),
    "scipy__scipy-1269": ("scipy__scipy/format_test_log.py",),
    "scipy__scipy-12562": ("scipy__scipy/format_test_log.py",),
    "scipy__scipy-12703": ("scipy__scipy/format_test_log.py",),
    "scipy__scipy-4143": ("scipy__scipy/format_test_log.py",),
    "scipy__scipy-14327": (
        "scipy__scipy/format_test_log.py",
        "scipy__scipy/pytest_case048_isolated.py",
        "common/pytest_no_dump.py",
    ),
    "ultrajson__ultrajson-426": ("ultrajson__ultrajson/070/format_test_log.py",),
    "ultrajson__ultrajson-441": ("ultrajson__ultrajson/071/format_test_log.py",),
}
