# Code4Projects — Audit fixes

From the Montaigne blog audit of 2026-12-21 (`/montaigne:advisor`, offline: external links not checked).
A to-do list: tick an item when it is done, and run the audit again to see what is left.

## Summary

97 posts, none with critical issues; no broken internal link; no duplicate title or description. 12 orphan posts, 48 posts not updated for 24 months.

Suggested order: the quick fixes, then page speed, then the orphans, then the writing, then the stale posts.

## 1. Quick fixes

Meta description over ~160 characters (search results cut it): shorten the excerpt.

- [ ] `how-amazon-web-services-security-and-compliance-works` — 182 characters
- [ ] `relational-database-service` — 171 characters
- [ ] `amazon-well-architected-framework` — 180 characters
- [ ] `a-step-by-step-amazon-relational-database-service-tutorial` — 177 characters
- [ ] `getting-started-with-kubernetes` — 177 characters
- [ ] `amazon-integrated-services-3` — 176 characters
- [ ] `the-ultimate-and-great-overview-of-aws-pricing-and-support` — 168 characters

Other:

- [ ] `amazon-ec2-for-beginners/` — `slug:` in the front matter ends with `/`: remove it (the URL stays the same)
- [ ] `definitive-amazon-ec2-tutorial-step-by-step-guide-beginners` — bare URL `http://19.15.10.10**`: give it link text, or put it in code if it is an example
- [ ] `kubernetes-services-cluster-ip-vs-nodeport-vs-loadbalancer-vs-ingress` — bare URL `http://localhost:8080/api/v1/proxy/namespaces/`: give it link text, or put it in code if it is an example
- [ ] `kubernetes-services-cluster-ip-vs-nodeport-vs-loadbalancer-vs-ingress` — bare URL `http://localhost:8080/api/v1/proxy/namespaces/default/services/my-internal-service:http/**`: give it link text, or put it in code if it is an example
- [ ] `best-programming-languages-2023` — no internal link: link related posts (`internal_links.py`)
- [ ] `getting-started-with-yaml` — no internal link: link related posts (`internal_links.py`)
- [ ] `understanding-a2a-the-protocol-for-agent-collaboration` — no internal link: link related posts (`internal_links.py`)
- [ ] `demystifying-agile-unleashing-flexibility-project-management` — no internal link: link related posts (`internal_links.py`)
- [ ] `how-to-install-youtube-kodi` — no internal link: link related posts (`internal_links.py`)

## 2. Page speed

Median page 160 KB: most pages are fine. What weighs:

- [ ] `/about-me/` — 4.8 MB, 100 images, 96 without `loading="lazy"`: lazy-load them, or show fewer
- [ ] List template (`/blog/page/N/`, `/category/…/page/N/`) — thumbnails without `loading="lazy"`: add it to the template, every list page gets lighter (up to 1.9 MB today)
- [ ] `/understanding-mcp-the-protocol-for-agent-tool-communication/` — 3.1 MB at first load
- [ ] `/understanding-a2a-the-protocol-for-agent-collaboration/` — 1.9 MB at first load
- [ ] `/from-domain-design-to-rest-api-building-fasturl-with-fastapi/` — 1.8 MB at first load
- [ ] `/projects-2/` — 1.4 MB: 3 images larger than shown, 6 without `loading="lazy"`

Images to make lighter (PNG/JPEG → WebP, and resize where larger than shown), the most bytes served first:

| Done | Image | Weight | Size | Pages |
| --- | --- | --- | --- | --- |
| [ ] | `/assets/img/llm-chatbot-part1.png` | 767 KB | 600×900 | 6 |
| [ ] | `/assets/img/from-domain-design-to-rest-api-building-fasturl-with-fastapi-hero.png` | 455 KB | 760×402 | 6 |
| [ ] | `/assets/img/llm-chatbot-part2.png` | 423 KB | 600×400 | 4 |
| [ ] | `/assets/img/understanding-mcp-protocol.png` | 393 KB | 600×328 | 4 |
| [ ] | `/assets/img/llm-chatbot-part4.png` | 347 KB | 600×400 | 4 |
| [ ] | `/assets/img/a2a-protocol-agent-collaboration.png` | 314 KB | 600×335 | 4 |
| [ ] | `/assets/img/llm-chatbot-part3.png` | 308 KB | 600×400 | 4 |
| [ ] | `/assets/img/how-a-neural-network-learns-training.webp` | 759 KB | 760×560 | 1 |
| [ ] | `/assets/img/building-a-python-cli-with-typer-the-modern-approach-to-the-command-pattern.png` | 181 KB | 760×400 | 4 |
| [ ] | `/assets/img/database-layer-with-sqlalchemy-python.jpg` | 158 KB | 1024×572 | 4 |
| [ ] | `/assets/img/fasturl-pydantic-validation.png` | 475 KB | 760×415 | 1 |
| [ ] | `/assets/img/mcp-and-a2a-full-picture.png` | 408 KB | 600×328 | 1 |
| [ ] | `/assets/img/mcp-transports.png` | 398 KB | 600×328 | 1 |
| [ ] | `/assets/img/fasturl-error-envelope.png` | 397 KB | 760×415 | 1 |
| [ ] | `/assets/img/a2a-capabilities.png` | 383 KB | 600×335 | 1 |
| [ ] | `/assets/img/a2a-vs-mcp.png` | 367 KB | 600×335 | 1 |
| [ ] | `/assets/img/fasturl-domain-model.png` | 357 KB | 760×415 | 1 |
| [ ] | `/assets/img/mcp-sandbox-guard.png` | 353 KB | 600×328 | 1 |
| [ ] | `/assets/img/mcp-problem.png` | 352 KB | 600×328 | 1 |
| [ ] | `/assets/img/a2a-collaboration-flow.png` | 348 KB | 600×335 | 1 |
| [ ] | `/assets/img/a2a-architecture.png` | 344 KB | 600×335 | 1 |
| [ ] | `/assets/img/mcp-protocol-flow.png` | 336 KB | 600×328 | 1 |
| [ ] | `/assets/img/mcp-tool-flow.png` | 327 KB | 600×328 | 1 |
| [ ] | `/assets/img/what-you-call-ai-isnt-that-intelligent-queen-3d.webp` | 282 KB | 854×480 | 1 |
| [ ] | `/assets/img/mcp-architecture.png` | 226 KB | 600×328 | 1 |
| [ ] | `/assets/img/mcp-dimensions.png` | 181 KB | 600×351 | 1 |
| [ ] | `/wp-content/uploads/2018/09/Droids-Main-Screen.png` | 171 KB | 270×540 | 1 |
| [ ] | `/assets/img/how-a-neural-network-learns-valley.svg` | 162 KB | — | 1 |
| [ ] | `/wp-content/uploads/2018/09/Droids-Game-Screen.png` | 149 KB | 270×540 | 1 |

## 3. Orphan posts

No other post or page links to them: link each from one or two related posts.

- [ ] `how-to-turn-your-kodi-media-center-torrent-machine` — How to turn your Kodi Media Center in a Torrent machine
- [ ] `how-to-install-youtube-kodi` — How to install Youtube Add-on on your Kodi Media Center
- [ ] `to-play-nintendo-ds-games-kodi-media-center` — How to play Nintendo DS games with Retropie on Kodi Media Center
- [ ] `to-transform-your-raspberry-media-center-nas` — How to transform your Raspberry Media Center in a NAS
- [ ] `android-programming-for-games-activity-lifecycle` — Android Programming for Games (Activity Lifecycle)
- [ ] `introduction-to-the-ibm-cloud-platform` — Introduction to the IBM Cloud platform
- [ ] `lets-start-building-the-game-framework` — Let’s start building the Game Framework
- [ ] `android-input-management-for-games` — Android Input Management for Games
- [ ] `how-amazon-web-services-security-and-compliance-works` — How Amazon Web Services Security and Compliance works
- [ ] `best-programming-languages-2023` — Best Programming Languages to Learn in 2023: A Developer's Guide
- [ ] `top-tools-software-developers` — Best Software Developer Tools to Consider in 2023
- [ ] `montaigne-ai-agent-blog-workflow` — Montaigne: The AI Agent That Runs My Blog from Idea to Publishing

## 4. Writing

Larger work, best done when a post is refreshed anyway. The columns show what the audit found:
readability below 55 (the blog's range is 55–75), external sources fewer than 3, passive voice over 15%,
figures without a source (not needed for numbers the post computes itself, as in the AI posts).
The audit lists at most four issues per post: run it again after a refresh.

| Done | Post | Points lost | Readability | External sources | Passive | Figures without source |
| --- | --- | --- | --- | --- | --- | --- |
| [ ] | `how-amazon-web-services-security-and-compliance-works` | 11 | 34 | 1 |  |  |
| [ ] | `relational-database-service` | 11 | 48 | 1 |  | 1 |
| [ ] | `best-programming-languages-2023` | 11 | 41 |  | 19.9% | 1 |
| [ ] | `getting-started-with-yaml` | 11 | 47 | 2 | 22.5% |  |
| [ ] | `android-programming-for-games-activity-lifecycle` | 10 | 49 | 1 | 34.5% |  |
| [ ] | `amazon-well-architected-framework` | 10 | 36 |  |  |  |
| [ ] | `a-step-by-step-amazon-relational-database-service-tutorial` | 10 | 48 | 1 |  |  |
| [ ] | `understanding-a2a-the-protocol-for-agent-collaboration` | 10 | 36 | 2 |  |  |
| [ ] | `designing-rest-apis-in-practice-a-kubernetes-case-study` | 10 | 40 | 2 | 19.2% |  |
| [ ] | `how-to-speed-up-android-virtual-device` | 9 | 47 | 0 |  |  |
| [ ] | `getting-started-with-kubernetes` | 9 | 45 |  |  |  |
| [ ] | `demystifying-agile-unleashing-flexibility-project-management` | 9 | 14 |  |  |  |
| [ ] | `containers-vs-virtual-machines-2025` | 9 | 42 | 1 |  |  |
| [ ] | `to-transform-your-raspberry-media-center-nas` | 8 | 49 | 1 |  |  |
| [ ] | `video-game-programming-principles` | 8 |  | 0 | 17.3% | 2 |
| [ ] | `getting-started-with-cloud-computing` | 8 | 45 | 2 |  |  |
| [ ] | `introduction-to-the-ibm-cloud-platform` | 8 | 39 | 2 |  |  |
| [ ] | `how-to-use-kubernetes-configmaps` | 8 | 46 |  |  |  |
| [ ] | `amazon-integrated-services-3` | 8 | 45 | 1 |  | 1 |
| [ ] | `the-ultimate-and-great-overview-of-aws-pricing-and-support` | 8 |  | 2 |  | 2 |
| [ ] | `bridging-gap-devops-software-development` | 8 | 15 |  |  | 1 |
| [ ] | `logging-in-a-flask-application-with-loguru` | 8 | 31 | 1 | 17.2% |  |
| [ ] | `building-a-python-cli-with-click-a-cleaner-approach-to-the-command-pattern` | 8 | 43 | 1 |  |  |
| [ ] | `build-your-own-llm-chatbot-with-python-and-langchain-part-2` | 8 | 32 | 1 |  |  |
| [ ] | `docker-security-best-practices` | 8 | 49 | 0 |  |  |
| [ ] | `database-layer-with-sqlalchemy-in-a-layered-python-architecture` | 8 | 46 | 2 |  |  |
| [ ] | `android-resources-management` | 7 |  | 2 | 30.2% |  |
| [ ] | `android-input-management-for-games` | 7 |  | 1 | 19.0% | 1 |
| [ ] | `beginners-guide-identity-access-management` | 7 | 50 | 1 |  |  |
| [ ] | `amazon-elastic-block-storage` | 7 |  | 1 |  |  |
| [ ] | `how-to-increase-amazon-ec2-availability-and-scalability` | 7 |  | 2 |  | 2 |
| [ ] | `ec2-auto-scaling-group-tutorial-for-beginners` | 7 | 49 | 0 |  | 1 |
| [ ] | `mastering-basics-css` | 7 |  |  | 34.0% | 2 |
| [ ] | `managing-application-configuration-in-python-with-pydantic-settings` | 7 | 23 | 2 | 25.2% |  |
| [ ] | `getting-started-with-docker-2025` | 7 | 46 | 2 |  |  |
| [ ] | `how-docker-compose-works-2025` | 7 | 45 | 1 |  |  |
| [ ] | `how-to-install-android-studio` | 6 |  | 1 |  |  |
| [ ] | `amazon-integrated-services-2` | 6 | 42 | 1 |  |  |
| [ ] | `definitive-amazon-ec2-tutorial-step-by-step-guide-beginners` | 6 |  | 2 |  |  |
| [ ] | `top-tools-software-developers` | 6 | 26 |  |  |  |
| [ ] | `how-to-set-up-your-next-python-project` | 6 | 35 |  |  | 1 |
| [ ] | `how-to-create-cron-jobs-in-python` | 6 | 41 | 0 |  |  |
| [ ] | `build-your-own-llm-chatbot-with-python-and-langchain-part-3` | 6 | 43 | 1 |  |  |
| [ ] | `build-your-own-llm-chatbot-with-python-and-langchain-part-4` | 6 | 44 | 1 |  |  |
| [ ] | `understanding-mcp-the-protocol-for-agent-tool-communication` | 6 |  | 1 |  |  |
| [ ] | `how-docker-networking-works-2025` | 6 |  | 0 |  |  |
| [ ] | `layered-architecture-with-fastapi-routers-services-and-repositories` | 6 | 43 |  |  |  |
| [ ] | `kodi-box-media-library` | 5 |  | 0 |  |  |
| [ ] | `to-play-nintendo-ds-games-kodi-media-center` | 5 | 49 |  |  |  |
| [ ] | `design-patterns-in-game-programming` | 5 |  |  | 20.7% | 1 |
| [ ] | `android-files-management` | 5 |  | 1 |  |  |
| [ ] | `kubernetes-services-cluster-ip-vs-nodeport-vs-loadbalancer-vs-ingress` | 5 |  | 1 |  |  |
| [ ] | `amazon-ec2-for-beginners/` | 5 |  | 2 |  | 2 |
| [ ] | `yaml-advanced-feature` | 5 |  |  | 17.9% |  |
| [ ] | `hidden-challenges-of-git-lessons-from-large-projects` | 5 | 42 |  |  |  |
| [ ] | `building-a-crud-web-application-with-flask` | 5 | 49 | 1 |  |  |
| [ ] | `build-your-own-llm-chatbot-with-python-and-langchain-part-1` | 5 | 39 |  |  |  |
| [ ] | `docker-image-best-practices` | 5 |  | 1 |  | 1 |
| [ ] | `async-and-event-loop-in-python-asyncio-in-practice` | 5 | 50 |  |  |  |
| [ ] | `from-domain-design-to-rest-api-building-fasturl-with-fastapi` | 5 | 44 |  |  |  |
| [ ] | `fastapi-async-background-tasks-and-error-handling` | 5 | 49 |  |  |  |
| [ ] | `how-to-create-an-android-application` | 4 |  | 1 |  |  |
| [ ] | `amazon-ebs-tutorial` | 4 |  | 1 |  |  |
| [ ] | `elastic-load-balancer-tutorial` | 4 |  | 1 |  |  |
| [ ] | `getting-started-with-html` | 4 |  |  | 32.8% |  |
| [ ] | `dont-fear-intelligent-machines-work-with-them` | 4 |  |  |  | 4 |
| [ ] | `android-graphics-programming-for-games` | 3 |  | 2 | 19.8% |  |
| [ ] | `lets-start-building-the-game-framework` | 3 |  | 1 | 20.0% |  |
| [ ] | `beyond-push-and-pull-understanding-git-core-concepts` | 3 |  | 2 |  |  |
| [ ] | `how-docker-volumes-work` | 3 |  | 1 |  |  |
| [ ] | `testing-python-applications-with-pytest-patterns-for-real-code` | 3 |  |  |  | 2 |
| [ ] | `android-game-programming` | 2 |  |  | 17.1% | 1 |
| [ ] | `dockerfile-and-building-custom-images` | 2 |  | 0 |  |  |
| [ ] | `how-a-neural-network-learns` | 2 |  |  |  | 4 |
| [ ] | `how-machines-learn` | 2 |  |  |  | 4 |
| [ ] | `what-a-large-language-model-is` | 2 |  |  |  | 2 |
| [ ] | `how-attention-works` | 2 |  |  |  | 3 |
| [ ] | `building-a-python-cli-with-the-command-pattern` | 1 |  | 2 |  |  |
| [ ] | `building-complete-website-pages-forms-gallery` | 1 |  | 1 |  | 1 |

## 5. Stale posts

Not updated for 24 months, the most at risk first (product versions and words like "currently" age
fastest). Refresh with `/montaigne:refresh <slug>`.

| Done | Post | Months | What may have aged |
| --- | --- | --- | --- |
| [ ] | `how-to-create-your-own-kubernetes-cluster` | 81 | Ubuntu 16.04; Currently; currently |
| [ ] | `definitive-amazon-ec2-tutorial-step-by-step-guide-beginners` | 69 | GCC 7.3; Glibc 2.26; Binutils 2.29.1 |
| [ ] | `top-tools-software-developers` | 46 | the latest |
| [ ] | `android-input-management-for-games` | 86 | at the moment; version 1.6; Android 2.0 |
| [ ] | `how-to-transform-kodi-media-center-retro-game-platform` | 116 | Mame 0.78; Mame 0.139; the latest |
| [ ] | `how-to-create-an-android-application` | 99 | Android 2.2; Android 4.0; On Android 4.2 |
| [ ] | `yaml-advanced-feature` | 46 | — |
| [ ] | `raspberry-media-center` | 120 | recently; HDD 2.5 |
| [ ] | `android-graphics-programming-for-games` | 89 | Section 3.7; Android 2.3 |
| [ ] | `amazon-well-architected-framework` | 70 | currently; the latest |
| [ ] | `how-to-configure-kodi-media-center` | 117 | the latest |
| [ ] | `how-to-install-youtube-kodi` | 117 | the latest |
| [ ] | `to-play-nintendo-ds-games-kodi-media-center` | 115 | is still in beta |
| [ ] | `design-patterns-in-game-programming` | 97 | Currently |
| [ ] | `getting-started-with-cloud-computing` | 95 | the latest |
| [ ] | `introduction-to-the-ibm-cloud-platform` | 95 | recently |
| [ ] | `getting-started-with-kubernetes` | 89 | version v1 |
| [ ] | `amazon-elastic-block-storage` | 69 | recently |
| [ ] | `a-step-by-step-amazon-relational-database-service-tutorial` | 65 | the latest |
| [ ] | `best-programming-languages-2023` | 47 | — |
| [ ] | `how-to-turn-your-kodi-media-center-torrent-machine` | 117 | — |
| [ ] | `kodi-box-media-library` | 117 | — |
| [ ] | `to-transform-your-raspberry-media-center-nas` | 110 | — |
| [ ] | `android-game-programming` | 99 | — |
| [ ] | `how-to-install-android-studio` | 99 | — |
| [ ] | `how-to-speed-up-android-virtual-device` | 99 | — |
| [ ] | `video-game-programming-principles` | 99 | — |
| [ ] | `android-programming-for-games-activity-lifecycle` | 96 | — |
| [ ] | `android-files-management` | 96 | — |
| [ ] | `android-resources-management` | 96 | — |
| [ ] | `lets-start-building-the-game-framework` | 87 | — |
| [ ] | `kubernetes-services-cluster-ip-vs-nodeport-vs-loadbalancer-vs-ingress` | 76 | — |
| [ ] | `how-to-use-kubernetes-configmaps` | 76 | — |
| [ ] | `amazon-web-services` | 71 | — |
| [ ] | `amazon-integrated-services-2` | 71 | — |
| [ ] | `amazon-integrated-services-3` | 71 | — |
| [ ] | `how-amazon-web-services-security-and-compliance-works` | 70 | — |
| [ ] | `the-ultimate-and-great-overview-of-aws-pricing-and-support` | 70 | — |
| [ ] | `beginners-guide-identity-access-management` | 69 | — |
| [ ] | `amazon-ec2-for-beginners/` | 69 | — |
| [ ] | `amazon-ebs-tutorial` | 66 | — |
| [ ] | `how-to-increase-amazon-ec2-availability-and-scalability` | 66 | — |
| [ ] | `elastic-load-balancer-tutorial` | 66 | — |
| [ ] | `ec2-auto-scaling-group-tutorial-for-beginners` | 65 | — |
| [ ] | `relational-database-service` | 65 | — |
| [ ] | `getting-started-with-yaml` | 46 | — |
| [ ] | `demystifying-agile-unleashing-flexibility-project-management` | 42 | — |
| [ ] | `bridging-gap-devops-software-development` | 42 | — |

