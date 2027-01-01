"""Build and test the standalone adapter using a checksum-pinned Lucene JAR."""

import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile
import zipfile


LUCENE_SHA512 = "e9236abc84e82a17cdbfb2291ec7ae16b286e62496b9922db5bbad31b1caca079a64a6edc5f002ad20a36951ddc25178d100a76d876120fcc1a28cdfc77bf8cc"
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def compile_java(sources, destination, classpath):
    destination.mkdir(parents=True, exist_ok=True)
    subprocess.run([
        "javac", "--release", "17", "-encoding", "UTF-8", "-Xlint:all", "-Werror",
        "-cp", classpath, "-d", str(destination), *map(str, sorted(sources)),
    ], check=True)


def build(lucene: Path):
    actual = hashlib.sha512(lucene.read_bytes()).hexdigest()
    if actual != LUCENE_SHA512:
        raise ValueError("Lucene 9.12.3 JAR checksum does not match")

    target = HERE / "target"
    target.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target) as temporary:
        work = Path(temporary)
        classes, tests = work / "classes", work / "tests"
        compile_java((HERE / "src/main/java").rglob("*.java"), classes, str(lucene))
        compile_java((HERE / "src/test/java").rglob("*.java"), tests, os.pathsep.join(map(str, (classes, lucene))))
        classpath = os.pathsep.join(map(str, (classes, tests, lucene)))
        subprocess.run(["java", "-cp", classpath, "org.fidelsearch.lucene.NormalizationConformance", str(ROOT / "spec/vectors/normalization.tsv")], check=True)
        subprocess.run(["java", "-cp", classpath, "org.fidelsearch.lucene.LuceneConformance"], check=True)

        artifact = work / "fidel-lucene-0.1.0.jar"
        with zipfile.ZipFile(artifact, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for path in sorted(classes.rglob("*.class")):
                archive.write(path, path.relative_to(classes).as_posix())
            for name in ("LICENSE-APACHE", "LICENSE-MIT"):
                archive.write(ROOT / name, f"META-INF/{name}")
        destination = target / artifact.name
        artifact.replace(destination)
        print(f"Built {destination}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lucene_jar", type=Path)
    args = parser.parse_args()
    build(args.lucene_jar.resolve())
