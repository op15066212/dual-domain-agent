"""Compare a user-supplied prompt body, never a full conversation or a host config."""
import argparse
from hashlib import sha256
from pathlib import Path

if __package__:
    from .release_input import release_input
else:
    from release_input import release_input


ROOT = Path(__file__).resolve().parents[1]


def compare_copy(body: str, data: bytes) -> bool:
    text = data.decode('utf8').replace('\r\n', '\n')
    return text.removesuffix('\n') == body


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--copy', type=Path, help='仅用户授权导出的 UTF-8 正文')
    args = parser.parse_args()
    try:
        version, body = release_input(lambda name: (ROOT / name).read_bytes()
                                      .decode('utf8').replace('\r\n', '\n'))
        print(f'材料 {version}  正文 SHA-256 {sha256(body.encode()).hexdigest()}')
        if args.copy is None:
            print('未提供副本：未核对实载。')
        elif not compare_copy(body, args.copy.read_bytes()):
            print('正文不同：检查版本、裁剪或宿主适配。')
            return 1
        else:
            print('副本一致。是否加载、行为是否改善须另验。')
    except (OSError, ValueError) as exc:
        print(f'材料或副本不可核验：{exc}')
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
