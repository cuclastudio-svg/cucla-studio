# KHO HÌNH RESET V2.2 — 16/12/2026
Chỉ dùng [visual_v22/manifest.json](../visual_v22/manifest.json) để xem pose và cảnh mẫu mới. scenes.json chỉ còn 4 nền mẫu; poses.json chỉ có pose preview V2.2. Các recipe/atlas cũ đã rút khỏi main. Sinh vật/nhân vật giữ lại để bảo toàn tài sản, không mặc định chọn vào tập mới. `python library/atlas.py --check` kiểm kho hiện tại; không sinh lại kho cũ. HOLD sản xuất cho tới khi tích hợp renderer mới, không đổi story hoặc dùng giọng. Hướng dẫn kho cũ phía dưới chỉ là lịch sử, phần topic rotation/learning không xung đột vẫn áp dụng.

# Studio resource banks · V1

Owner-approved: 15 alternating series, reuse relevant assets, bright reference covers, fixed mascot body scale with flexible pose/location, and variety across all existing poses.

## Start here
- topics.json: primary series + provisional weights. playlist_id is null until actual YouTube playlist verified. Classification does not create or publish playlists.
- scenes.json: reusable source-backed recipes for scenes, backgrounds and assets. Each records bilingual aliases, callable function, context, camera, contact, world and limitations. New art is marked new_needs_visual_review, never silently approved.
- poses.json: every V41 pose, matching intent/surfaces/minimum time. Appropriate scene beats usage frequency. Never force all poses into one video.
- thumbnail_rules.json: pinned owner-approved dinosaur cover, exact repository reference, shared logo/font, fixed rig scale, flexible pose and anchor, provisional measured brightness/saturation guardrails.
- Learning Bank records: episode/series/scene/pose/cover evidence after production. Use latest REGISTERED version per episode, exclude failed attempts and duplicates. Counts reflect available evidence, not an assertion of all historical channel videos.

## Editorial commands
From main, obtain learning-bank as a separate checkout (git clone --branch learning-bank --single-branch <repo> learning-bank), then:
```bash
python library/planner.py topics
python library/planner.py search "siêu anh hùng" --kind scene
python library/planner.py search "biển sâu" --kind background --surface deep_water
python library/planner.py pose-coverage
python library/planner.py pose "đào đất" --surface ground --seconds 5
```
Search uses accent-insensitive bilingual keyword/phrase aliases and context filters; it is deterministic retrieval, not an embedding or AI image model. Read limits and visually validate before reuse; do not blindly apply highest score. Different series can share art. Keep world continuity, change scale/camera/palette only as appropriate; new asset = register new unique id, tags and callable recipe plus test. No new rendering workflow per episode.

## New story contract
Add library_schema: 1, series_id, learning_applied (two relevant IDs), cover.template: bright_v1, scene_ids and pose_intent in each beat. Explicit pose41 must have compatible cucla contact and sufficient duration. Other valid base rig actions are not prohibited; do not shoehorn poses. Use planner to propose least-used compatible options. Recalculate science review_hash once metadata is finalized. Legacy episodes are exempt until explicitly migrating to schema 1. Do not rewrite their published masters.

Cover set must expose cover_background(c,t), without mascot or wordmark; compositor adds a single rig at fixed scale 650, configurable x/y/pose/u/look/gaze_y, fixed logo x584 y355 width310, two-line title with yellow band. No height override. Measured extents keep mascot in safe region; bounded grading applies only to background. Visual comparison with distribution/episodes/vach_da.jpg still required; numeric color thresholds are initial guardrails, not a guarantee of aesthetic quality. Existing cover_art remains for legacy. Do not generate substitute mascot art.

Quality checks: library-checks workflow validates source catalog, planner, six new backgrounds, two actual thumbnail render tests. produce.py preflights new story and thumbnail before TTS. Record user comments and asset gaps as lessons; do not call automatic training or public publishing.

## Production adoption contract

Read feature_contract.json before any upgrade. A registered module is not a finished feature until a real production consumer and regression test exist, and a successful actual episode record proves use. New schema 1 beats require continuity {world,location,transition,why}; custom sets require camera_intent (locked/push/pull/reaction) and camera_reason. If all camera shots are locked, document locked_camera_reason. The existing director, stage renderer and frame visitor validate/use these fields; actual zoom range and rendered pose IDs are recorded. These are bounded initial lens moves, not a full cinematic engine or visual continuity guarantee. No speculative audience metrics or automatic creative PASS.


## Use indexed backgrounds directly
For suitable stationary-narrator episodes, set story.set = "bank_sets". Each beat uses exactly one scene_ids entry from lab, micro_world, future_city, desert or snow; use place="jungle" as the renderer's underlying lane, and a cucla contact actor with matching surface (indoor/indoor/ground/sand/ground) and action="stand". Choose appropriate poses and distinct composition. This adapter draws the real registered function, not a placeholder or the catalog text. For a complex shot, use a proper custom set and physical contact logic instead; do not reduce scientific action to a stationary presenter merely to reuse art. The underwater background is intentionally not connected to grounded-mascot production until there is a dedicated rig/vehicle. The cover must select cover.background_id from the actual episode backgrounds. The real renderer and frame visitor record background_frames; learning records distinguish declared_scene_usage from rendered_background_frames. Existing custom sets do not yet have per-asset execution counters; no claim of measured usage for them.


## Adaptive sound and humor
Every schema-1 custom-set episode uses the adaptive original score (quiet33 edition 34); existing episodes retain legacy edition 33. Choose audio_intent per beat when appropriate: air, step, leaf, chirp, reveal, chime, swish, impact, comic, hush; auto resolves from the action/role. Explicit humor metadata is optional and must make sense in the story: humor {kind,reason}, kind contrast/misunderstanding/reaction/reversal/physical/deadpan, only on fictional beats. Do not force jokes into scientific facts. The audio engine selects and synthesizes the accent and briefly reduces music at the beat's hit; it never edits Elio's narration. audio26 validates the actual premix cues and measured music RMS reduction, and Learning Bank stores sound usage. Do not count a gag as successful with viewers without analytics or feedback. Review the actual audio before editorial approval.

## Creative review evidence
Schema-1 production after technical QC must create creative_review.json and creative_contact.jpg from the final MP4 with frame-level mascot composition proof. Missing/mismatched evidence blocks export. Repeated composition, similar adjacent samples and long beats are review flags, not automatic aesthetic failures. The report and contact sheet persist in Learning Bank; technical PASS is not creative approval. Review the actual video and record timestamped feedback; never invent an artistic score.

## Audience V1
Daily audience.yml reads existing authorized YouTube public videos matched by approved delivery receipt and source SHA; no publish calls, no new OAuth scope. Store snapshots in learning-bank/audience. Planner topics reads comparable day-7 (days 6–8) counts, one sample per episode, at least three per series before tie-break influence. Rotation stays primary. Missing stats are unknown, not zero; this is not retention or causal proof. FB needs read_insights and confirmed video metric support; TikTok needs video.list and confirmed public video ID, not upload publish_id. Do not change current publishing scopes before verifying portal availability and owner consent.

TikTok V1 requests video.list and user.info.stats in addition to existing upload/basic scopes. Read-only snapshots store channel counters and latest 20 public video counters separately in tiktok; unmatched video IDs are not attached to production episodes or used to rank series. Reauthorization is owner-driven, no existing token deletion. Scope availability and actual API success must be verified after reauthorization.

Facebook Insights V1: owner-only /fbstats requests read_insights and pages_manage_engagement plus existing posting scopes; verifies grants and Page identity before saving credentials. Reads lifetime metrics for up to 12 verified public receipts; Reel plays and 3-second Video views are explicitly different metrics. Missing values stay null, no cross-platform ranking. TikTok live snapshot verified in 49065712161-1.json; still no exact episode match for manually posted videos. No extra public posts on deployment.

YouTube extended consent: daily audience snapshots query per-video average view duration/percentage and retention bins for up to eight verified public videos, only if scope is present. Missing/lagged reports are not zero. Playlist sync is separate, authenticated, additive only: exact owned title match, verified public video receipt, exact production record identity or approved legacy mapping, persistent uncertainty guard before creation/insertion. No delete, visibility change to existing playlists, or automatic new video posting. Existing duplicate names hold. API retention bins are not scene-level causality.

Playlist rate-limit policy: maximum three new playlist creates per sync; HTTP 429 pauses all further writes for at least an hour (or Retry-After if longer, capped at 24h), checks inventory again on the next scheduled sync. Unknown network outcomes stay HOLD. The one-time civilization migration is tied to verified 49067823616-1 HTTP 429 evidence and never clears another pending request. Existing videos are not republished.

Playlist completion V2 recovers both pinned explicit 429 incidents (civilization and history) separately; other uncertain requests remain HOLD. Extra two-hour GitHub schedule checks only playlists, skips API calls once the latest inventory verifies all 15 IDs, and retains normal daily audience/playlist sync. Versioned endpoint prevents old deployed code from making additional playlist writes during rollout. Cooldown and three-create batch cap remain mandatory.


## Cinematic background bank V2
`python library/planner.py backgrounds` maps all 15 series to 30 new reusable recipes; `topics` includes the same inventory. `python studio/v8/cinematic_bank.py work/cinematic-bank` renders original 1080×1920 composites and separate RGBA layers, plus atlas. Search bilingual aliases; legacy_only means prefer alternatives, never delete historical source. Ready-for-stationary-narrator adapter only when surface is explicit; unsupported micro/deep-water/space/impossible scenes are illustration plates pending appropriate rig. Landscape needs its own reframing. Keep new art reviewable, register source and samples, never predeclare artistic PASS.


12 transparent props are registered in scenes.json as asset recipes and exported under transparent-props/*.png; query with `python library/planner.py search "sóng cong" --kind asset`. These are composable Cairo 2D sources, not flattened backgrounds. L057 adds context-specific scene details after inspecting render tests.
