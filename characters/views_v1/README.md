# RETIRED FOR CỤC LẠ — visual V2.2
Dàn nhân vật/Bíp được bảo toàn; bản thiết kế Cục Lạ V1 đã rút khỏi main. Xem [registry mới](../../visual_v22/README.md). Các mô tả dưới đây chỉ là lịch sử, không nhập lại/không dùng cho tập mới.

# Character views V1 — design library (HOLD)
Separate from the original cast_v3 and live Shorts engine. Source hashes are recorded in registry.json.
Eight azimuths plus overhead, high and low 3/4 are the target for all eight characters. The 17 draft PNGs for Cục Lạ/Bíp are committed under drafts/ with exact Git blob hashes. The companion ZIP/text pack is a backup; import_pack.py verifies it and refuses overwrites. Cục Lạ's sheet direction was accepted by the owner; Bíp is pending visual review. These are transparent static sprites, not animated rigs. Six human turnarounds are still pending artwork.
Cục Lạ: dark faceted head, single round amber eye, gold/blue goggles, silver short body, wide yellow trousers, red ribbon, grip at waistband. Bíp: blue faceted quadruped, yellow eyes, cream muzzle, yellow backwards cap, gold chain, yellow toes and lightning tail; no gender or human speech. Reject red-cap / white-eye redesigns. Preserve the reference silhouettes and exact proportions of the current cast.
## Short templates
profiles.json defines the shared 9:16 solo and duo composition presets, retaining the original production engine by default. preview.py is an independent dry-run composition check, not a video animation engine. Example: python characters/views_v1/preview.py --cucla back --bip rear_left_135 --out /tmp/preview.png
## QA / activation
1. Verify exact PNGs, inspect every view against the locked original, verify edge mask, foot/bed anchor, scale, tail/accessory continuity. Separate pillow/rocks from reusable sprites before animated use.
2. Owner approval per view; add independently drawable body parts, blink/eye target and grip/feet/contact anchors. Test lip/gesture, walk, turns, depth/occlusion. Do not claim the contact sheet is a rig.
3. Test old Shorts, new solo and duo shots plus 16:9 scene. Integrate in the live renderer only after passing; never substitute a flat flip or stretch for a missing new view. No automatic public posting.
