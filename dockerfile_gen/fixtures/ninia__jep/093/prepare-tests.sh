ulimit -c 0 || exit 2
python setup.py build || exit 2
ln -sf jep.cpython-35m-x86_64-linux-gnu.so build/lib.linux-x86_64-3.5/libjep.so || exit 2
export LD_LIBRARY_PATH="/opt/anaconda3/lib:build/lib.linux-x86_64-3.5:${LD_LIBRARY_PATH:-}"
export LD_PRELOAD=/opt/anaconda3/lib/libpython3.5m.so.1.0
