#!/usr/bin/env python3
"""소스 묶음: python3 tools/pack_sources.py <버전> <out.txt>  — 손으로 쓴 소스·도구·시험·그림 기록을 한 파일로(생성물은 index.html 안에 있음)"""
import os, sys
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
ver, out = sys.argv[1], sys.argv[2]
FILES = '''README.md CHANGELOG.md
src/index.html src/style.css src/data.js src/core.js src/hist.js src/ai.js src/ui3d.js src/fx.js src/voice.js src/duel.js src/ui_panels.js src/bios.js src/cine.js
build/patch_v04_ui3d.py build/patch_v04_panels.py build/v07/p1_core.py build/v07/p2_audio.py build/v07/p3_fx.py build/v07/p4_ui.py
build/v071/p1_job.py build/v071/p2_job_ui.py build/v071/p3_trans.py build/v071/p4_edge.py build/v071/p5_zone.py build/v071/p5b_zone_ui.py build/v071/p5c_fac.py build/v071/p6_econ.py build/v071/p7_tactic.py build/v071/p7b_tactic_ui.py build/v071/p8_plots.py build/v071/p8b_plots_ui.py build/v071/p9_loyalty.py
build/v081/p1_peace.py build/v081/p1b_peace_hook.py build/v081/p2_peace_ramp.py build/v081/p3_peace_ui.py build/v081/p4_status_core.py build/v081/p5_status_map.py build/v081/p6_status_ui.py build/v081/p7_touchup.py build/v081/p8_migrate.py
build/v09/p1_core.py build/v09/p2_ai.py build/v09/p3_ui.py build/v09/p4_monthly.py build/v09/p5_ui2.py build/v09/p6_touch.py build/v09/p7_spare.py
build/v091/p1_wording.py build/v091/p2_tactic_params.py build/v091/p3_tactics.py build/v091/p4_peace.py build/v091/p5_migrate.py
build/v092/p1_home.py build/v092/p2_unit.py build/v092/p3_dialogs.py build/v092/p4_logs.py build/v092/p5_polish.py build/v092/p6_build.py
build/v093/p1_lots_crit.py build/v093/p2_talk.py build/v093/p3_talk_more.py build/v093/apply.sh
build/v010/p1_core.py build/v010/p2_ai.py build/v010/p3_ui.py build/v010/apply.sh
build/v0101/p1_adv.py build/v0101/p2_fsel_site.py build/v0101/p3_saves.py build/v0101/apply.sh
build/v011/p1_small.py build/v011/p2_recruit.py build/v011/p3_supply.py build/v011/p4_counsel.py build/v011/p5_zoom.py build/v011/apply.sh
    build/v012/p1_tactic.py build/v012/p2_fac.py build/v012/p3_share.py build/v012/p4_sound.py build/v012/p5_deploy.py build/v012/p6_more.py build/v012/apply.sh dev/v012_voice_plan.md
build/v0121/p1_dlcap.py build/v0121/apply.sh
build/v013/p1_duel_core.py build/v013/p2_duel_ui.py build/v013/p3_voice.py build/v013/apply.sh tools/make_voice_v013.py voice13/lines.py voice13/jobs.tsv voice13/qa.py voice13/voiceqa.py tests/duel13.js tests/d24.py tests/d25.py
build/v014/p1_dip_core.py build/v014/p2_dip_ui.py build/v014/p3_touch.py build/v014/apply.sh tests/dip14.js tests/d26.py
build/v015/p1_terrain.py build/v015/p2_terrain_ui.py build/v015/apply.sh tools/terrain15.py tests/terr15.js tests/d27.py
build/v016/p1_core16.py build/v016/p2_ui16.py build/v016/apply.sh tests/ai16.js tests/d28.py
build/v017/p1_roster17.py build/v017/apply.sh tools/roster17.py tools/por17_prompt.py tools/dl_por17.py art/por17_scenes.tsv art/por17_ids.tsv tests/roster17.js tests/d29.py tests/d30.py
build/v018/p1_tactics18.py build/v018/p2_unit18.py build/v018/p3_ui18.py build/v018/p4_title18.py build/v018/p5_fac18.py build/v018/p6_sound18.py build/v018/p7_ram18.py build/v018/p8_march18.py build/v018/p9_corps18.py build/v018/apply.sh
tools/roster18.py tools/por18_prompt.py tools/make_title18.py tools/make_audio_v018.py tools/snap_split.py art/por18_scenes.tsv art/por18_ids.tsv tests/tac18.js tests/aim18.js tests/d31.py
build/v0181/q1_back181.py build/v0181/apply.sh tests/back181.js tests/d32.py
build/v019/p1_v019.py build/v019/apply.sh tests/bio19.js tests/d33.py
build/v0191/r1_fade191.py build/v0191/apply.sh
build/v020/s1_map.py build/v020/s2_scene.py build/v020/s3_css.py build/v020/s4_ui.py build/v020/s5_flow.py build/v020/s6_staff.py build/v020/s7_duel.py build/v020/s8_fx.py build/v020/apply.sh build/v020/terrain.sh tools/add_base20.py tools/terrain20.py tests/v20.js tests/d34.py
build/v021/s1_gates.py build/v021/s2_rules.py build/v021/s3_trans.py build/v021/s4_ui.py build/v021/s5_css.py build/v021/apply.sh build/v021/terrain.sh build/v021/measure_recruit.js build/v021/gates.log tools/gates21.py tools/terrain21.py tests/v21.js tests/d35.py
build/v022/s1_tex.py build/v022/s2_hold.py build/v022/s3_rules.py build/v022/s4_flow.py build/v022/s5_ui.py build/v022/s6_css.py build/v022/apply.sh build/v022/terrain.sh build/v022/gates.log build/v022/units.log tools/gates22.py tools/units22.py tests/v22.js tests/d36.py tests/d37.py
build/v0221/s1_fix.py build/v0221/apply.sh build/v0221/audio.log build/v0221/por.log tools/make_audio_v0221.py tools/por0221_fix.py art/por0221_focus.tsv tests/d38.py
build/v023/s1_core.py build/v023/s2_ui.py build/v023/s3_birth.py build/v023/apply.sh build/v023/roster.log build/v023/fn.py tools/hist23.py tools/roster23.py build/roster.v0221.js tests/v23.js tests/d39.py
build/v024/s1_rules.py build/v024/s2_duel.py build/v024/apply.sh build/v024/roster.log tools/por24_prompt.py tools/make_pack24.py tools/ids24.py art/por24_scenes.tsv art/por24_faces.tsv art/por24_out/crops.tsv tests/v24.js tests/d40.py tests/d41.py tools/por25_prompt.py art/por25_scenes.tsv
build/v025/s1_ui.py build/v025/apply.sh build/v025/roster.log build/v025/audio.log tools/make_audio_v025.py tools/dl_lines.py art/por25_faces.tsv art/por25_out/crops.tsv audio25/jobs.tsv tests/v25.js tests/d42.py
build/v026/s1_map.py build/v026/apply.sh build/v026/pack.log tools/map4.py tools/por26_prompt.py art/por26_poses.tsv art/por26_faces.tsv art/por26_out/crops.tsv art/map4/jobs.tsv art/map4/tiles.json tests/d43.py
build/v027/_p.py build/v027/s1_small.py build/v027/s2_sheet.py build/v027/s3_map.py build/v027/s4_panels.py build/v027/apply.sh tests/d44.py
build/v028/_p.py build/v028/s1_rules.py build/v028/s2_ui.py build/v028/s3_map.py build/v028/apply.sh build/v028/por/make.sh tools/por28_fix.py tools/por28_build.py tools/por28_prompt.py tools/inkfix_trial.py art/por28_scan.tsv art/por28_refs.tsv art/por28_ids.tsv art/por28_faces.tsv art/por28_faces_main.tsv art/por28_faces_p253.tsv art/por28_faces_pool.tsv tests/v28.js tests/d45.py
build/v0281/_p.py build/v0281/s1_back.py build/v0281/apply.sh
build/v029/_p.py build/v029/s0_ver.py build/v029/s1_sol.py build/v029/s2_rules.py build/v029/s3_ui.py build/v029/s4_corps.py build/v029/sol_block.js build/v029/apply.sh tools/sol29_prompt.py tools/sol29_make.py art/sol29_refs.tsv art/sol29_ids.tsv tests/v29.js tests/d46.py
build/v030/_p.py build/v030/s0_ver.py build/v030/s1_terr.py build/v030/s2_diff.py build/v030/s3_ploy.py build/v030/s4_rank.py build/v030/apply.sh tests/v30.js tests/d47.py
build/v031/_p.py build/v031/s0_ver.py build/v031/s1_item.py build/v031/s2_tie.py build/v031/s3_talk.py build/v031/s4_tech.py build/v031/s5_ui_item.py build/v031/s6_ui_talk.py build/v031/s7_ui_tech.py build/v031/s8_sol.py build/v031/apply.sh build/v031/measure.js build/v031/measure.log tools/sol31_prompt.py tools/sol31_make.py art/sol31_refs.tsv art/sol31_ids.tsv tests/v31.js tests/d48.py
build/v032/_p.py build/v032/s0_ver.py build/v032/s1_scen.py build/v032/s2_wx.py build/v032/s3_ui_wx.py build/v032/s4_ui_wipe.py build/v032/s5_ui_era.py build/v032/s6_text.py build/v032/apply.sh build/v032/roster.log build/v032/measure.js build/v032/measure.log tools/cloud32.py tests/v32.js tests/d49.py
build/v033/_p.py build/v033/s0_ver.py build/v033/s1_cine.py build/v033/s2_flow.py build/v033/s3_bgm.py build/v033/s4_sw.py build/v033/apply.sh build/v033/video.log build/v033/bgm.log build/v033/hue_raw.log build/v033/hue_final.log tools/vid33_prompt.py tools/vid33_lut.py tools/vid33_make.py tools/vid33_hue.py tools/bgm33_prompt.py tools/bgm33_make.py art/vid33/prompts.json art/bgm33/prompts.json tests/v33.js tests/d50.py
build/v034/_p.py build/v034/s0_ver.py build/v034/s1_flicker.py build/v034/s2_ui.py build/v034/s3_bgm.py build/v034/s4_hold.py build/v034/s5_corpsmap.py build/v034/s6_push.py build/v034/s7_skill.py build/v034/tool_build_og.py build/v034/apply.sh tools/make_og.py tests/v34.js tests/d51.py
build/v035/_p.py build/v035/s0_ver.py build/v035/s1_rules.py build/v035/s1b_counter.py build/v035/s2_sound.py build/v035/s3_fx.py build/v035/s4_ui.py build/v035/apply.sh build/v035/audio.log tools/make_audio_v035.py tests/v35.js tests/d52.py
build/v036/_p.py build/v036/s0_ver.py build/v036/s1_rules.py build/v036/s2_ui.py build/v036/s3_more.py build/v036/s4_sw.py build/v036/apply.sh tests/v36.js tests/d53.py
build/v037/_p.py build/v037/s0_ver.py build/v037/s1_rules.py build/v037/s2_ui.py build/v037/s3_bios.py build/v037/s4_sw.py build/v037/apply.sh build/v037/video.log tools/make_pack37.py tools/vid37_prompt.py tools/vid37_make.py art/vid37/prompts.json tests/v37.js tests/d54.py
build/v038/_p.py build/v038/s0_ver.py build/v038/s1_up.py build/v038/s2_war.py build/v038/s3_ui.py build/v038/s4_roster.py build/v038/apply.sh tests/v38.js tests/d55.py
build/v039/_p.py build/v039/s0_ver.py build/v039/s1_cap.py build/v039/s2_barracks.py build/v039/s3_rankcap.py build/v039/s4_men.py build/v039/s5_up_back.py build/v039/apply.sh tools/make_pack39.py tests/v39.js tests/d56.py
build/v040/_p.py build/v040/s0_ver.py build/v040/s1_tie.py build/v040/s2_summon.py build/v040/s3_recruit.py build/v040/s4_works.py build/v040/s5_tienote.py build/v040/apply.sh tools/make_works40.py tests/v40.js tests/d57.py
build/v0401/_p.py build/v0401/s0_ver.py build/v0401/s1_logo.py build/v0401/apply.sh build/v0401/video.log tools/logo401_make.py art/logo401/prompts.json art/logo401/aaronk_logo.svg tests/d58.py
build/v0402/_p.py build/v0402/s0_ver.py build/v0402/s1_white.py build/v0402/apply.sh build/v0402/video.log
build/v041/_p.py build/v041/s0_ver.py build/v041/s1_save.py build/v041/s2_unit.py build/v041/s3_hint.py build/v041/s4_works.py build/v041/s5_screen.py build/v041/s6_rules.py build/v041/s7_advisor.py build/v041/s8_help.py build/v041/s9_sound.py build/v041/apply.sh build/v041/bgm.log tools/bgm41_prompt.py tools/bgm41_make.py tools/voice41_make.py voice41/lines.py voice41/align.json tests/v41.js tests/d59.py
build/v042/_p.py build/v042/s0_ver.py build/v042/s1_duel.py build/v042/s2_warm.py build/v042/duel.js build/v042/duelfx.js build/v042/duelart.js build/v042/duel42.css build/v042/apply.sh build/v042/harness.py tools/duel42_start.py tools/duel42_make.py art/duel42/clips.py tests/d60.py
build/v043/_p.py build/v043/s1_rival.py build/v043/s2_coal.py build/v043/s3_ui.py build/v043/apply.sh tests/v43.js tests/d61.py
build/v044/_p.py build/v044/hist.js build/v044/histart.js build/v044/s1_hist.py build/v044/s2_ui.py build/v044/s3_chron.py build/v044/apply.sh tools/hist44_prompt.py tools/hist44_make.py art/hist44/prompts.json tests/v44.js tests/d62.py
build/v045/_p.py build/v045/s1_map.py build/v045/s2_navy.py build/v045/s3_south.py build/v045/s4_ui.py build/v045/s5_3d.py build/v045/s6_sw.py build/v045/apply.sh build/v045/ships.json build/v045/dock.json build/v045/nav.json tools/map45.py tools/bake45.py tools/map45_tiles.py tools/navy45_make.py tools/por45_prompt.py tools/make_pack45.py art/navy45/prompts.json art/navy45/faces.tsv tests/v45.js tests/d63.py
src/war.js build/v046/_p.py build/v046/war.js build/v046/s1_war.py build/v046/apply.sh tools/battle46_prompt.py tools/battle46_lut.py tools/battle46_make.sh art/battle46/prompts.json tests/v46.js tests/d64.py
src/guide.js build/v047/_p.py build/v047/guide.js build/v047/s1_guide.py build/v047/apply.sh tests/d65.py
src/chron.js build/v048/_p.py build/v048/chron.js build/v048/s1_chron.py build/v048/apply.sh tests/d66.py
src/rel.js build/v049/_p.py build/v049/rel.js build/v049/histart.js build/v049/s1_rel.py build/v049/apply.sh tools/affair49_prompt.py tools/affair49_make.py art/affair49/prompts.json tests/v49.js tests/d67.py
src/grand.js build/v050/_p.py build/v050/grand.js build/v050/histart.js build/v050/s1_grand.py build/v050/apply.sh tools/grand50_prompt.py tools/grand50_make.py art/grand50/prompts.json tests/v50.js tests/d68.py
src/tribes.js build/v051/_p.py build/v051/tribes.js build/v051/histart.js build/v051/s1_tribe.py build/v051/help.js build/v051/s2_help.py build/v051/apply.sh tools/tribe51_prompt.py tools/tribe51_make.py art/tribe51/prompts.json tests/v51.js tests/d69.py
build/v052/_p.py build/v052/names.json build/v052/s1_names.py build/v052/apply.sh tests/v52.js tests/d70.py
src/isle.js build/v053/_p.py build/v053/isle.js build/v053/histart.js build/v053/s1_land.py build/v053/s2_isle.py build/v053/s3_fix.py build/v053/apply.sh tools/map53.py tools/bake53.py tools/isle53_prompt.py tools/isle53_make.py tools/make_pack53.py art/isle53/prompts.json art/isle53/faces.tsv tests/v53.js tests/d71.py
build/v054/_p.py build/v054/s1_rule.py build/v054/s2_ui.py build/v054/apply.sh tests/v54.js tests/d72.py
build/v055/_p.py build/v055/s1_rule.py build/v055/s2_ui.py build/v055/s3_net.py build/v055/apply.sh tests/v55.js tests/d73.py tests/d74.py tools/net55.py
build/v0551/_p.py build/v0551/s1_logo.py build/v0551/apply.sh tools/logo551_make.py
src/lang.js src/tally.js build/v056/_p.py build/v056/lang.js build/v056/tally.js build/v056/s1_lang.py build/v056/s2_fix.py build/v056/s3_tally.py build/v056/apply.sh tools/i18n.py tools/langpack.py tests/v56.js tests/d75.py tests/d76.py tests/d77.py
i18n/ja.tsv i18n/ja_names.tsv i18n/ja_bios.tsv i18n/ja_voice.tsv i18n/ja_page.tsv i18n/ja_ctx.tsv pwa/manifest.ja.webmanifest pwa/ja/index.html
pwa/manifest.webmanifest pwa/sw.js
tools/geo.py tools/mapgen2.py tools/bake3d.py tools/bake3d_ink.py tools/make_sprites.py tools/make_sprites_ink.py tools/make_roster.py tools/make_portraits.py tools/make_assets_ink.py
tools/build.py tools/pack_sources.py tools/fetch_art.py tools/contact.py tools/dl_por2.py tools/dl_por3.py
tools/por5_prompt.py tools/dl_por5.py tools/facebox.py tools/make_assets_v05.py tools/qa_por5.py
tools/por7_prompt.py tools/por7_plan.py tools/dl_por7.py tools/qa_por7.py tools/dl_audio7.py tools/make_audio_v07.py tools/make_audio_v012.py tools/make_icons.py
tools/add_plots.py tools/make_assets_v08.py tools/por93_prompt.py tools/dl_por93.py
tests/sim.js tests/fuzz.js tests/dist.js tests/floor.js tests/zonecheck.js tests/tac7.js tests/job8.js tests/loy8.js tests/bal8.js tests/rush8.js tests/adv9.js tests/poach9.js tests/tac91.js tests/tacuse91.js tests/exp91.js tests/peace91.js tests/tac93.js tests/corps10.js tests/corpsatk10.js tests/corpsrun10.js tests/corpsbench10.js tests/corpsreal10.js tests/adv101.js tests/tie11.js tests/sup11.js tests/cns11.js tests/fac12.js tests/regress.sh tests/browser.py
tests/d1.py tests/d2.py tests/d2b.py tests/d3.py tests/d4.py tests/d5.py tests/d6.py tests/d7.py tests/d8.py tests/d9.py tests/d10.py tests/d11.py tests/d12.py tests/d13.py tests/d14.py tests/d15.py tests/d16.py tests/d17.py tests/d18.py tests/d19.py tests/d20.py tests/d21.py tests/d22.py tests/d23.py tests/text92.py tests/shot93.py tests/shot101.py tests/shot101b.py tests/shot11.py tests/shot11b.py tests/shot11c.py tests/b9.py
art/por3_ids.tsv art/spr3_jobs.tsv art/prompts-v0.4.txt
art/por5_ids.tsv art/por5_scenes.tsv art/por5_scenes_f.tsv art/por5_scenes_pilot.tsv art/por5_focus.tsv art/prompts-v0.5.txt art/por5_progress.md
art/por7_ids.tsv art/por7_scenes.tsv art/por7_focus.tsv art/por7_ab.tsv art/por7_submit.tsv art/prompts-v0.7.txt audio7/jobs.tsv
art/por8_out/crops.tsv art/por93_ids.tsv art/por93_submit.tsv art/por93_faces_all.tsv art/por93_out/crops.tsv'''.split()
NEXT = os.environ.get('NEXT', '').split(); FILES = [f for f in FILES if not any(n in f for n in NEXT)]      # v0.46: 아직 그 판에 없던 파일은 뺀다
BAD = ('X-Amz-', 'Signature=', 'AWSAccessKeyId', 'Bearer ', 'cloudfront.net', 'api_key', 'secret')
parts = ['삼국지 천하도 %s — 소스 묶음. 각 파일은 "=====8<===== 경로" 줄로 시작한다. 생성물(src/assets.js, mapdata.js, map3d.js, sprites.js, roster.js, sfxdata.js, voicedata.js)은 index.html 안에 들어 있다. 음악(bgm/*.mp3)과 아이콘(pwa/icons/)은 따로 올린 파일 그대로다. 이전 판의 그림 기록(art/manifest.tsv, spr_jobs.tsv, por2_jobs.tsv)은 dev/sources-v0.3.txt 에 있다.\n' % ver]
for f in FILES:
    s = open(os.path.join(root, f), encoding='utf-8').read()
    for b in BAD:
        if b in s and f != 'tools/pack_sources.py': raise SystemExit('refusing to pack %s: contains %r' % (f, b))
    parts.append('\n=====8<===== %s\n' % f); parts.append(s if s.endswith('\n') else s + '\n')
open(out, 'w', encoding='utf-8').write(''.join(parts))
print('packed', len(FILES), 'files →', out, os.path.getsize(out), 'bytes')
