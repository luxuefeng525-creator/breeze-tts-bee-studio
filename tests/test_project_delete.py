# coding: utf-8
"""删除项目：一个项目只能加不能减，列表越长越难用（用户 2026-11-29 反馈）。

约束：只删数据库行与项目级资产，**不动磁盘上已生成的视频/配音**；
重复删除要给 404，不能假装成功。
"""
from __future__ import annotations

import json
import sqlite3
import threading
import urllib.error
import urllib.request

import pytest

import panel as P
import api.router as R


@pytest.fixture(scope="module")
def app(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("del-data")
    old_db, old_ready = R._DB_PATH, R._db_ready
    R._DB_PATH = tmp / "tasks.db"
    R._db_ready = False
    old_data = (P.DATA, P.REFS, P.AUDIOS)
    P.DATA, P.REFS, P.AUDIOS = tmp, tmp / "refs", tmp / "audio"
    for d in (P.DATA, P.REFS, P.AUDIOS):
        d.mkdir(parents=True, exist_ok=True)
    server = P.ThreadingHTTPServer(("127.0.0.1", 0), P.Handler)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{port}", tmp
    server.shutdown()
    R._DB_PATH, R._db_ready = old_db, old_ready
    P.DATA, P.REFS, P.AUDIOS = old_data


def _seed(db_path, pid: str) -> None:
    R._db_init()
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            "INSERT INTO scripts(project_id,title,genre,shots_json,prompt,llm_backend,created_at)"
            " VALUES(?,?,?,?,?,?,?)",
            (pid, "待删项目", "", json.dumps({"shots": [{"scene_no": 1}]}), "", "", "2026-11-29T00:00:00"),
        )
        conn.execute("INSERT INTO scenes(project_id,scenes_json,updated_at) VALUES(?,?,?)",
                     (pid, "[]", "2026-11-29T00:00:00"))
        conn.execute(
            "INSERT INTO ab_metrics(project_id,version,day,updated_at) VALUES(?,?,?,?)",
            (pid, "A", "2026-11-29", "2026-11-29T00:00:00"),
        )
        conn.commit()


def _delete(url):
    req = urllib.request.Request(url, method="DELETE")
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status, json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


def test_delete_project_removes_rows(app):
    base, tmp = app
    pid = "proj-delete-test"
    _seed(tmp / "tasks.db", pid)

    code, data = _delete(f"{base}/api/bee/script/{pid}")
    assert code == 200 and data.get("ok") is True, data

    with sqlite3.connect(tmp / "tasks.db") as conn:
        for table in ("scripts", "scenes", "ab_metrics", "export_jobs"):
            n = conn.execute(f"SELECT COUNT(*) FROM {table} WHERE project_id=?", (pid,)).fetchone()[0]
            assert n == 0, (table, n)


def test_delete_unknown_project_is_404(app):
    base, _tmp = app
    code, data = _delete(f"{base}/api/bee/script/proj-not-exist")
    assert code == 404, (code, data)


def test_frontend_has_project_delete_and_active_persistence():
    """静态契约：项目卡要能删、刷新后回到上次选中的项目、资产库可收起。"""
    from pathlib import Path

    src = (Path(__file__).resolve().parents[1] / "web" / "bee-studio.html").read_text(encoding="utf-8")
    assert "async function deleteProject(" in src
    assert 'class="pc-del"' in src
    assert "localStorage.setItem('bee-active-project'" in src
    assert "localStorage.getItem('bee-active-project')" in src
    # 删除必须二次确认，且说明不动已生成的文件
    assert "已经生成到磁盘的视频/配音文件不会被删除" in src
    # 33 个项目时四个空资产组会把列表挤没：资产库默认收起，有真实内容才展开
    assert 'id="assetsToggle"' in src and 'id="assetsPane"' in src
    assert "function syncAssetsPane(" in src
    assert "#assetsPane.collapsed" in src
    # 项目搜索与右栏收敛
    assert 'id="projectsSearch"' in src and 'id="projectsSearchWrap"' in src
    assert "state.projQuery" in src
    assert "function setupInspectorMore(" in src
    assert "id = 'inspMore'" in src or "details.id = 'inspMore'" in src
