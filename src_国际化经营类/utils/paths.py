from pathlib import Path
import os


def project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def dataset_dir() -> Path:
    return project_root() / "dataset"


def config_dir() -> Path:
    return project_root() / "config"


def mappings_dir() -> Path:
    return project_root() / "mappings"


def ensure_dirs() -> None:
    dataset = dataset_dir()
    cfg = config_dir()
    mp = mappings_dir()
    dataset.mkdir(parents=True, exist_ok=True)
    cfg.mkdir(parents=True, exist_ok=True)
    mp.mkdir(parents=True, exist_ok=True)


def control_variables_paths() -> dict:
    base = Path("/Users/jiangzixi/Downloads/上市公司分析/上市公司常用控制变量2000-2024（未剔除未缩尾）")
    return {
        "data_dictionary_csv": base / "上市公司常用控制变量2000-2024（未剔除未缩尾）_数据字典.csv",
        "csv": base / "上市公司常用控制变量2000-2024（未剔除未缩尾）.csv",
        "xlsx": base / "上市公司常用控制变量2000-2024（未剔除未缩尾）.xlsx",
    }


def env_or_default(key: str, default_value: str) -> str:
    v = os.getenv(key)
    if v is None or len(v.strip()) == 0:
        return default_value
    return v
