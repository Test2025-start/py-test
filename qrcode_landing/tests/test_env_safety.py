"""env-safety-guardrails 的核心护栏测试。

运行：cd qrcode_landing && py -m pytest tests/test_env_safety.py -v
（无 pytest 时：py tests/test_env_safety.py，用断言跑）
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from shared.env_registry import load_registry, get_env, list_envs, is_valid_env, RegistryError


def test_registry_loads_and_validates():
    r = load_registry()
    assert "dev" in r["environments"]
    assert "prod" in r["environments"]
    assert list_envs() == ["dev", "prod"]


def test_registry_required_fields():
    for env in list_envs():
        entry = get_env(env)
        for field in ("config_file", "repo_url", "branch", "output_dir", "deploy_config_file"):
            assert entry.get(field), f"{env} missing {field}"


def test_invalid_env_raises():
    try:
        get_env("staging")
        assert False, "should have raised"
    except RegistryError:
        pass
    assert not is_valid_env("staging")


def test_prod_config_filename_is_correct():
    """核心 bug 修复：PROD 配置文件名必须是 current_config_prod.json，不是 current_config.json。"""
    assert get_env("prod")["config_file"] == "current_config_prod.json"


def test_app_prod_does_not_return_default_config():
    """PROD _load_config 返回真实配置（LUXE Jewelry），而非 DEFAULT_CONFIG（Your Brand）。"""
    import admin.app as appmod
    appmod.CURRENT_ENV["env"] = "prod"
    cfg = appmod._load_config()
    brand = cfg.get("brand", {}).get("name")
    bn = brand.get("en") if isinstance(brand, dict) else brand
    assert bn and bn != "Your Brand", f"PROD still returning DEFAULT_CONFIG: {bn}"


def test_prod_fail_loud_on_missing():
    """PROD 配置缺失时 fail-loud，不回退默认值。"""
    import admin.app as appmod
    appmod.CURRENT_ENV["env"] = "prod"
    orig = appmod._get_config_path
    appmod._get_config_path = lambda: orig().parent / "nonexistent_prod.json"
    try:
        try:
            appmod._load_config()
            assert False, "should have raised"
        except RuntimeError:
            pass
    finally:
        appmod._get_config_path = orig


def test_deploy_prod_confirm_gate():
    """PROD 部署 confirm=False 必须中止，不执行推送。"""
    from shared.deploy import deploy
    ok, msg = deploy("prod", confirm=False)
    assert not ok
    assert "确认" in msg


def test_deploy_load_config_uses_registry():
    """部署配置的 repo_url/branch 由注册表覆盖（防漂移）。"""
    from shared.deploy import load_deploy_config
    dc = load_deploy_config("prod")
    assert dc["repo_url"] == get_env("prod")["repo_url"]
    assert dc["branch"] == get_env("prod")["branch"]
    # token 已解密（不以 PLAIN: 开头）
    if dc["token"]:
        assert not dc["token"].startswith("PLAIN:")


def test_get_output_dir_uses_registry():
    from shared.deploy import get_output_dir
    assert get_output_dir("dev").name == "output_dev"
    assert "test_site" in str(get_output_dir("prod"))


def _run_all():
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    passed = 0
    for fn in fns:
        try:
            fn()
            print(f"  PASS  {fn.__name__}")
            passed += 1
        except Exception as e:
            print(f"  FAIL  {fn.__name__}: {e}")
    print(f"\n{passed}/{len(fns)} tests passed")
    return passed == len(fns)


if __name__ == "__main__":
    sys.exit(0 if _run_all() else 1)
