"""
Rich per-event content (tasks, rewards, tips, flavor text) info.
"""
from __future__ import annotations

# id -> {name, description, duration, repeat, start_date, seed_start_date,
#        image, disclaimer, tips, informations, details_lines, tasks, rewards}
# tasks/rewards entries: {title, description, lines} where `lines` are
# pre-rendered, ready to drop into a Discord embed field.
EVENT_CONTENT: dict[str, dict] = {
    'community': {
        'id': 'community',
        'name': 'Community',
        'description': 'Join our community.',
        'duration': 'Always',
        'repeat': 0,
        'start_date': None,
        'seed_start_date': None,
        'image': "community.png",
        'disclaimer': None,
        'tips': [],
        'informations': [
            'This is a special event everyone gets upon unlocking the calendar (**Town Hall 4** and **Chapter 4**).',
            'This event resets at **UTC 00:00**.'
        ],
        'details_lines': [
            '**Community**',
            'By joining our official community, you can keep up with the latest updates, events, and more information about the game. Enjoy *Avatar Legends: Realms Collide* with leaders from around the world!'
        ],
        'tasks': [{
            'title': None,
            'description': None,
            'lines': [
                '• **Visit either Discord, X, Facebook, Instagram or TikTok**\n└ **100x** <:gem:1552242012663586866> Gem\n└ <:gem:1552242012663586866> ~100 Gems'
            ]
        }],
        'rewards': []
    },
    'path-to-development': {
        'id': 'path-to-development',
        'name': 'Path to Development',
        'description': 'Upgrade the Town Hall and make your city more Powerful!',
        'duration': 'Always',
        'repeat': 0,
        'start_date': None,
        'seed_start_date': None,
        'image': 'development.png',
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [],
        'informations': [
            'This is a special event everyone gets upon unlocking the calendar (**Town Hall 4** and **Chapter 4**).'
        ],
        'details_lines': [
            'Upgrade the Town Hall and make your city more Powerful!'
        ],
        'tasks': [{
            'title': None,
            'description': None,
            'lines': [
                '• **Achieve Town Hall Level 5**\n└ **100x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **60min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,860 Gems',
                '',
                '• **Achieve Town Hall Level 8**\n└ **200x** <:gem:1552242012663586866> Gem, **2x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **2x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **180min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~3,780 Gems',
                '',
                '• **Achieve Town Hall Level 11**\n└ **300x** <:gem:1552242012663586866> Gem, **3x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **3x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **300min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~5,700 Gems',
                '',
                '• **Achieve Town Hall Level 14**\n└ **400x** <:gem:1552242012663586866> Gem, **4x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **4x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **600min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~7,800 Gems',
                '',
                '• **Achieve Town Hall Level 17**\n└ **500x** <:gem:1552242012663586866> Gem, **5x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **5x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **900min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~9,900 Gems',
                '',
                '• **Achieve Town Hall Level 20**\n└ **600x** <:gem:1552242012663586866> Gem, **6x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **6x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **1,200min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~12,000 Gems',
                '',
                '• **Achieve Town Hall Level <Missing>**\n└ **700x** <:gem:1552242012663586866> Gem, **7x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **7x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **2,400min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~15,000 Gems',
                '',
                '• **Achieve Town Hall Level <Missing>**\n└ **800x** <:gem:1552242012663586866> Gem, **8x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **8x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **3,600min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~18,000 Gems',
                '',
                '• **Achieve Town Hall Level 27**\n└ **900x** <:gem:1552242012663586866> Gem, **9x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **9x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **4,800min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~21,000 Gems',
                '',
                '• **Achieve Town Hall Level 30**\n└ **1,000x** <:gem:1552242012663586866> Gem, **10x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **10x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **6,000min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~24,000 Gems'
            ]
        }],
        'rewards': []
    },
    'link-account': {
        'id': 'link-account',
        'name': 'Link Account',
        'description': 'Link your account to keep your progress safe and claim a special gift!',
        'duration': 'Always',
        'repeat': 0,
        'start_date': None,
        'seed_start_date': None,
        'image': None,
        'disclaimer': None,
        'tips': [],
        'informations': [
            'Account linking can be managed in [Leader Profile > Settings > Account].'
        ],
        'details_lines': [
            'Link your account to keep your progress safe and claim a special gift!'
        ],
        'tasks': [{
            'title': None,
            'description': None,
            'lines': [
                '• **Link your account**\n└ **300x** <:gem:1552242012663586866> Gem'
            ]
        }],
        'rewards': []
    },
    'purrification': {
        'id': 'purrification',
        'name': 'Purrification',
        'description': 'Defeat the Shattered Skulls step by step to purify the land!',
        'duration': 'Always',
        'repeat': 0,
        'start_date': None,
        'seed_start_date': None,
        'image': "rob.png",
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [
            'There is no need to rush this event. It is permanent.',
            'Depending on the server age, you may have to wait for milestones to unlock in the Chronicle of Harmony before you can defeat higher Shattered Skull enemies.',
            'Levels 26 to 30 require access to Zone 3, which is only available after reaching *Gate 3* in the Chronicle of Harmony, and your alliance must have conquered a Gate 3.',
            'You can attack with multiple troops. However, a single maxed-out troop is able to defeat all enemies in this event.'
        ],
        'informations': [
            'This is a special event everyone gets upon unlocking the calendar (**Town Hall 4** and **Chapter 4**).'
        ],
        'details_lines': [
            'The Shattered Skulls who follow Father Glowworm are gradually increasing in Power. You must build your strength, lead your benders and heroes, and defeat the Shattered Skulls step by step to purify the land.'
        ],
        'tasks': [{
            'title': None,
            'description': None,
            'lines': [
                '• **Defeat Shattered Skull - Level 1 Fuzhi**\n└ **100x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **30m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 1. Purification Event Chest',
                '',
                '• **Defeat Shattered Skull - Level 2 Toghrul**\n└ **100x** <:gem:1552242012663586866> Gem, **2x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **30m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 2. Purification Event Chest',
                '',
                '• **Defeat Shattered Skull - Level 3 Fuzhi**\n└ **100x** <:gem:1552242012663586866> Gem, **3x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **30m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 3. Purification Event Chest',
                '',
                '• **Defeat Shattered Skull - Level 4 Toghrul**\n└ **100x** <:gem:1552242012663586866> Gem, **4x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **30m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 4. Purification Event Chest',
                '',
                '• **Defeat Shattered Skull - Level 5 Fuzhi**\n└ **100x** <:gem:1552242012663586866> Gem, **5x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **30m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 5. Purification Event Chest',
                '',
                '• **Defeat Shattered Skull - Level 6 Fuzhi**\n└ **150x** <:gem:1552242012663586866> Gem, **6x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 6. Purification Event Chest',
                '',
                '• **Defeat Shattered Skull - Level 7 Fuzhi**\n└ **150x** <:gem:1552242012663586866> Gem, **7x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 7. Purification Event Chest',
                '',
                '• **Defeat Shattered Skull - Level 8 Toghrul**\n└ **150x** <:gem:1552242012663586866> Gem, **8x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 8. Purification Event Chest',
                '',
                '• **Defeat Shattered Skull - Level 9 Fuzhi**\n└ **150x** <:gem:1552242012663586866> Gem, **9x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 9. Purification Event Chest',
                '',
                '• **Defeat Shattered Skull - Level 10 Toghrul**\n└ **150x** <:gem:1552242012663586866> Gem, **10x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 10. Purification Event Chest',
                '',
                '• **Defeat Shattered Skull - Level 11 Amur**\n└ **200x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 11. Purification Event Chest',
                '',
                '• **Defeat Shattered Skull - Level 12 Lushan**\n└ **200x** <:gem:1552242012663586866> Gem, **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **5x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 12. Purification Event Chest',
                '',
                '• **Defeat Shattered Skull - Level 13 Amur**\n└ **200x** <:gem:1552242012663586866> Gem, **2x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **5x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 13. Purification Event Chest',
                '',
                '• **Defeat Shattered Skull - Level 14 Lushan**\n└ **200x** <:gem:1552242012663586866> Gem, **2x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **5x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 14. Purification Event Chest',
                '',
                '• **Defeat Shattered Skull - Level 15 Amur**\n└ **200x** <:gem:1552242012663586866> Gem, **3x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **5x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 15. Purification Event Chest',
                '',
                '• **Defeat Shattered Skull - Level 16 Lushan**\n└ **250x** <:gem:1552242012663586866> Gem, **3x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **5x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 16. Purification Event Chest',
                '',
                '• **Defeat Shattered Skull - Level 17 Amur**\n└ **250x** <:gem:1552242012663586866> Gem, **4x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 17. Purification Event Chest',
                '',
                '• **Defeat Shattered Skull - Level 18 Lushan**\n└ **250x** <:gem:1552242012663586866> Gem, **4x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **5x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 18. Purification Event Chest',
                '',
                '• **Defeat Shattered Skull - Level 19 Amur**\n└ **250x** <:gem:1552242012663586866> Gem, **5x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 19. Purification Event Chest',
                '',
                '• **Defeat Shattered Skull - Level 20 <Missing>**\n└ **250x** <:gem:1552242012663586866> Gem, **5x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **5x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 20. Purification Event Chest',
                '',
                '• **Defeat Shattered Skull - Level 21 <Missing>**\n└ **300x** <:gem:1552242012663586866> Gem, **6x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 21. Purification Event Chest',
                '',
                '• **Defeat Shattered Skull - Level 22 Kyro**\n└ **300x** <:gem:1552242012663586866> Gem, **6x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **5x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 22. Purification Event Chest',
                '',
                '• **Defeat Shattered Skull - Level 23 Kyro**\n└ **300x** <:gem:1552242012663586866> Gem, **7x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 23. Purification Event Chest',
                '',
                '• **Defeat Shattered Skull - Level 24 Kyro**\n└ **300x** <:gem:1552242012663586866> Gem, **7x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **5x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 24. Purification Event Chest',
                '',
                '• **Defeat Shattered Skull - Level 25 Kyro**\n└ **300x** <:gem:1552242012663586866> Gem, **8x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 25. Purification Event Chest',
                '',
                '• **Defeat Shattered Skull - Level 26 Chanyu**\n└ **500x** <:gem:1552242012663586866> Gem, **8x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **5x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 26. Purification Event Chest',
                '',
                '• **Defeat Shattered Skull - Level 27 Chanyu**\n└ **500x** <:gem:1552242012663586866> Gem, **9x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 27. Purification Event Chest',
                '',
                '• **Defeat Shattered Skull - Level 28 Chanyu**\n└ **500x** <:gem:1552242012663586866> Gem, **9x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **5x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 28. Purification Event Chest',
                '',
                '• **Defeat Shattered Skull - Level 29 Chanyu**\n└ **500x** <:gem:1552242012663586866> Gem, **10x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 29. Purification Event Chest',
                '',
                '• **Defeat Shattered Skull - Level 30 Chanyu**\n└ **500x** <:gem:1552242012663586866> Gem, **10x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **5x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 30. Purification Event Chest'
            ]
        }],
        'rewards': []
    },
    'website': {
        'id': 'website',
        'name': 'Official Website',
        'description': 'Visit our website.',
        'duration': 'Always',
        'repeat': 0,
        'start_date': None,
        'seed_start_date': None,
        'image': "website.png",
        'disclaimer': None,
        'tips': [],
        'informations': [
            'This is a special event everyone gets upon unlocking the calendar (**Town Hall 4** and **Chapter 4**).'
        ],
        'details_lines': [
            '**Official Website**',
            'Visit our website for the latest game news, exclusive in-game currency, amazing gallery, and 100 free gems!'
        ],
        'tasks': [{
            'title': None,
            'description': None,
            'lines': [
                '• **Visit avatarrealmscollide.com**\n└ **100x** <:gem:1552242012663586866> Gem\n└ <:gem:1552242012663586866> ~100 Gems'
            ]
        }],
        'rewards': []
    },
    'avatar-day-festival': {
        'id': 'avatar-day-festival',
        'name': 'Avatar Day Festival',
        'description': 'Complete the missions to earn Aang Cookies!',
        'duration': 5,
        'repeat': 28,
        'start_date': None,
        'seed_start_date': {
            'SEED_A': '2026-03-30',
            'SEED_B': '2026-04-08',
            'SEED_B2': '2026-04-22',
            'SEED_C': '2026-04-15',
            'SEED_C2': '2026-04-01'
        },
        'image': "cookie.png",
        'disclaimer': None,
        'guide': [
            '🍪 Keep checking previous days to see which goals you still need to reach.',
            '└ Check for synergies with other events to optimise when you hit goals!',
            '🍪 You only need to rush Day 5 of the event!',
            '└ Save some AP potions just in case.',
            '└ Collect all your free scrolls first, then fill up to 15.',
            '🍪 Spend your Aang Cookies in the shop at the top of the events panel.',
            '└ Prioritise Legendary Spirit Shards and Badges.',
            '└ Token event shops are the cheapest place to get hero talent reset items.',
            '└ Any leftover tokens are saved and can be used next time.'
        ],
        'tips': [
            'You can continue purchasing rewards for an additional day after the event ends.',
            'You can receive a total of 117 Aang Cookies throughout the event.'
        ],
        'informations': [],
        'details_lines': [
            'Join the festivities honoring avatars and enjoy amazing rewards!',
            '1. Different goals will be presented each day throughout the duration of the festival.',
            '2. Upon completing the goals, you will receive **Aang Cookie**.',
            '3. Collect **Aang Cookie** to exchange for amazing rewards.'
        ],
        'tasks': [
            {
                'title': 'Day 1 - I (Login)',
                'description': None,
                'lines': [
                    '• **Log in for 1 Day**\n└ **1x** <:aangcookie:1552563559953727498> Aang Cookie, **1x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **10,000x** <:cab:1552248868576698368> Food, **10,000x** <:wood:1552248876176637993> Wood, **10,000x** <:stone:1552248885311832064> Stone',
                    '',
                    '• **Log in for 2 Days**\n└ **2x** <:aangcookie:1552563559953727498> Aang Cookie, **2x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **20,000x** <:cab:1552248868576698368> Food, **20,000x** <:wood:1552248876176637993> Wood, **20,000x** <:stone:1552248885311832064> Stone',
                    '',
                    '• **Log in for 3 Days**\n└ **3x** <:aangcookie:1552563559953727498> Aang Cookie, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **30,000x** <:cab:1552248868576698368> Food, **30,000x** <:wood:1552248876176637993> Wood, **30,000x** <:stone:1552248885311832064> Stone',
                    '',
                    '• **Log in for 4 Days**\n└ **4x** <:aangcookie:1552563559953727498> Aang Cookie, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **40,000x** <:cab:1552248868576698368> Food, **40,000x** <:wood:1552248876176637993> Wood, **40,000x** <:stone:1552248885311832064> Stone',
                    '',
                    '• **Log in for 5 Days**\n└ **5x** <:aangcookie:1552563559953727498> Aang Cookie, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **50,000x** <:cab:1552248868576698368> Food, **50,000x** <:wood:1552248876176637993> Wood, **50,000x** <:stone:1552248885311832064> Stone'
                ]
            },
            {
                'title': 'Day 1 - II (Recruitment)',
                'description': None,
                'lines': [
                    '• **Recruit 3,000 Benders**\n└ **1x** <:aangcookie:1552563559953727498> Aang Cookie, **1x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup, **50,000x** <:cab:1552248868576698368> Food, **50,000x** <:wood:1552248876176637993> Wood, **50,000x** <:stone:1552248885311832064> Stone',
                    '',
                    '• **Recruit 6,000 Benders**\n└ **3x** <:aangcookie:1552563559953727498> Aang Cookie, **2x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup, **150,000x** <:cab:1552248868576698368> Food, **150,000x** <:wood:1552248876176637993> Wood, **150,000x** <:stone:1552248885311832064> Stone',
                    '',
                    '• **Recruit 12,000 Benders**\n└ **5x** <:aangcookie:1552563559953727498> Aang Cookie, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **3x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup, **250,000x** <:cab:1552248868576698368> Food, **250,000x** <:wood:1552248876176637993> Wood, **250,000x** <:stone:1552248885311832064> Stone',
                    '',
                    '• **Recruit 20,000 Benders**\n└ **10x** <:aangcookie:1552563559953727498> Aang Cookie, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **5x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup, **500,000x** <:cab:1552248868576698368> Food, **500,000x** <:wood:1552248876176637993> Wood, **500,000x** <:stone:1552248885311832064> Stone'
                ]
            },
            {
                'title': 'Day 2 - I (AP)',
                'description': None,
                'lines': [
                    '• **Use 500 AP**\n└ **1x** <:aangcookie:1552563559953727498> Aang Cookie, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **50,000x** <:cab:1552248868576698368> Food, **50,000x** <:wood:1552248876176637993> Wood, **50,000x** <:stone:1552248885311832064> Stone',
                    '',
                    '• **Use 1,000 AP**\n└ **3x** <:aangcookie:1552563559953727498> Aang Cookie, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **150,000x** <:cab:1552248868576698368> Food, **150,000x** <:wood:1552248876176637993> Wood, **150,000x** <:stone:1552248885311832064> Stone',
                    '',
                    '• **Use 2,000 AP**\n└ **5x** <:aangcookie:1552563559953727498> Aang Cookie, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **250,000x** <:cab:1552248868576698368> Food, **250,000x** <:wood:1552248876176637993> Wood, **250,000x** <:stone:1552248885311832064> Stone'
                ]
            },
            {
                'title': 'Day 2 - II (Field resources)',
                'description': None,
                'lines': [
                    '• **Gather 100,000 Resources from the Field**\n└ **1x** <:aangcookie:1552563559953727498> Aang Cookie, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **5x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **5x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **5x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                    '',
                    '• **Gather 200,000 Resources from the Field**\n└ **2x** <:aangcookie:1552563559953727498> Aang Cookie, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **10x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **10x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **10x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                    '',
                    '• **Gather 400,000 Resources from the Field**\n└ **3x** <:aangcookie:1552563559953727498> Aang Cookie, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **15x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **15x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **15x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                    '',
                    '• **Gather 800,000 Resources from the Field**\n└ **5x** <:aangcookie:1552563559953727498> Aang Cookie, **2x** <:GoldenParchment:1552241998931427349> Golden Scroll, **2x** <:ConstructionAccelerator:1552242714815373353> 1h Construction Speedup, **2x** <:RecruitmentAccelerator:1552242719181639692> 1h Recruitment Speedup, **2x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup'
                ]
            },
            {
                'title': 'Day 3 - I (Construction)',
                'description': None,
                'lines': [
                    '• **Increase Power by 20,000 with Construction**\n└ **1x** <:aangcookie:1552563559953727498> Aang Cookie, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **5x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **5x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **5x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                    '',
                    '• **Increase Power by 40,000 with Construction**\n└ **3x** <:aangcookie:1552563559953727498> Aang Cookie, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **1x** <:ConstructionAccelerator:1552242714815373353> 1h Construction Speedup, **1x** <:RecruitmentAccelerator:1552242719181639692> 1h Recruitment Speedup, **1x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup',
                    '',
                    '• **Increase Power by 60,000 with Construction**\n└ **5x** <:aangcookie:1552563559953727498> Aang Cookie, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **2x** <:ConstructionAccelerator:1552242714815373353> 1h Construction Speedup, **2x** <:RecruitmentAccelerator:1552242719181639692> 1h Recruitment Speedup, **2x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup'
                ]
            },
            {
                'title': 'Day 3 - II (Expedition)',
                'description': None,
                'lines': [
                    '• **Complete 10 Expedition missions**\n└ **1x** <:aangcookie:1552563559953727498> Aang Cookie, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **50,000x** <:cab:1552248868576698368> Food, **50,000x** <:wood:1552248876176637993> Wood, **50,000x** <:stone:1552248885311832064> Stone',
                    '',
                    '• **Complete 20 Expedition missions**\n└ **3x** <:aangcookie:1552563559953727498> Aang Cookie, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **150,000x** <:cab:1552248868576698368> Food, **150,000x** <:wood:1552248876176637993> Wood, **150,000x** <:stone:1552248885311832064> Stone',
                    '',
                    '• **Complete 30 Expedition missions**\n└ **5x** <:aangcookie:1552563559953727498> Aang Cookie, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **250,000x** <:cab:1552248868576698368> Food, **250,000x** <:wood:1552248876176637993> Wood, **250,000x** <:stone:1552248885311832064> Stone'
                ]
            },
            {
                'title': 'Day 4 - I (City resources)',
                'description': None,
                'lines': [
                    '• **Harvest 10,000 Resources in the City**\n└ **1x** <:aangcookie:1552563559953727498> Aang Cookie, **2x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **10,000x** <:cab:1552248868576698368> Food, **10,000x** <:wood:1552248876176637993> Wood, **10,000x** <:stone:1552248885311832064> Stone',
                    '',
                    '• **Harvest 50,000 Resources in the City**\n└ **2x** <:aangcookie:1552563559953727498> Aang Cookie, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **30,000x** <:cab:1552248868576698368> Food, **30,000x** <:wood:1552248876176637993> Wood, **30,000x** <:stone:1552248885311832064> Stone',
                    '',
                    '• **Harvest 100,000 Resources in the City**\n└ **3x** <:aangcookie:1552563559953727498> Aang Cookie, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **50,000x** <:cab:1552248868576698368> Food, **50,000x** <:wood:1552248876176637993> Wood, **50,000x** <:stone:1552248885311832064> Stone',
                    '',
                    '• **Harvest 150,000 Resources in the City**\n└ **5x** <:aangcookie:1552563559953727498> Aang Cookie, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **150,000x** <:cab:1552248868576698368> Food, **150,000x** <:wood:1552248876176637993> Wood, **150,000x** <:stone:1552248885311832064> Stone'
                ]
            },
            {
                'title': 'Day 4 - II (Research)',
                'description': None,
                'lines': [
                    '• **Increase Power by 15,000 with Research**\n└ **1x** <:aangcookie:1552563559953727498> Aang Cookie, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **1x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **1x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **1x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                    '',
                    '• **Increase Power by 30,000 with Research**\n└ **3x** <:aangcookie:1552563559953727498> Aang Cookie, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **1x** <:ConstructionAccelerator:1552242714815373353> 1h Construction Speedup, **1x** <:RecruitmentAccelerator:1552242719181639692> 1h Recruitment Speedup, **1x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup',
                    '',
                    '• **Increase Power by 45,000 with Research**\n└ **5x** <:aangcookie:1552563559953727498> Aang Cookie, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **2x** <:ConstructionAccelerator:1552242714815373353> 1h Construction Speedup, **2x** <:RecruitmentAccelerator:1552242719181639692> 1h Recruitment Speedup, **2x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup'
                ]
            },
            {
                'title': 'Day 5 - I (Shattered Skulls)',
                'description': None,
                'lines': [
                    '• **Defeat 5 Shattered Skulls**\n└ **1x** <:aangcookie:1552563559953727498> Aang Cookie, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **20,000x** <:cab:1552248868576698368> Food, **20,000x** <:wood:1552248876176637993> Wood, **20,000x** <:stone:1552248885311832064> Stone',
                    '',
                    '• **Defeat 10 Shattered Skulls**\n└ **3x** <:aangcookie:1552563559953727498> Aang Cookie, **2x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **50,000x** <:cab:1552248868576698368> Food, **50,000x** <:wood:1552248876176637993> Wood, **50,000x** <:stone:1552248885311832064> Stone',
                    '',
                    '• **Defeat 20 Shattered Skulls**\n└ **5x** <:aangcookie:1552563559953727498> Aang Cookie, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **150,000x** <:cab:1552248868576698368> Food, **150,000x** <:wood:1552248876176637993> Wood, **150,000x** <:stone:1552248885311832064> Stone',
                    '',
                    '• **Defeat 30 Shattered Skulls**\n└ **7x** <:aangcookie:1552563559953727498> Aang Cookie, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **250,000x** <:cab:1552248868576698368> Food, **250,000x** <:wood:1552248876176637993> Wood, **250,000x** <:stone:1552248885311832064> Stone'
                ]
            },
            {
                'title': 'Day 5 - II (Scrolls)',
                'description': None,
                'lines': [
                    '• **Use 5 Scrolls**\n└ **1x** <:aangcookie:1552563559953727498> Aang Cookie, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **2x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **2x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **2x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                    '',
                    '• **Use 10 Scrolls**\n└ **3x** <:aangcookie:1552563559953727498> Aang Cookie, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **5x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **5x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **5x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                    '',
                    '• **Use 15 Scrolls**\n└ **5x** <:aangcookie:1552563559953727498> Aang Cookie, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:ConstructionAccelerator:1552242714815373353> 1h Construction Speedup, **1x** <:RecruitmentAccelerator:1552242719181639692> 1h Recruitment Speedup, **1x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup'
                ]
            }
        ],
        'rewards': [
            {
                'title': 'Avatar Day Festival Exchange',
                'description': None,
                'lines': [
                    '• **1x** <:aangcookie:1552563559953727498> ➔ **50,000x** <:cab:1552248868576698368> Food',
                    '• **1x** <:aangcookie:1552563559953727498> ➔ **50,000x** <:wood:1552248876176637993> Wood',
                    '• **1x** <:aangcookie:1552563559953727498> ➔ **50,000x** <:stone:1552248885311832064> Stone',
                    '• **1x** <:aangcookie:1552563559953727498> ➔ **25,000x** <:coin:1552248845210091522> Gold',
                    '• **1x** <:aangcookie:1552563559953727498> ➔ **60min** <:Accelerator:1552248439260315729> Speedup',
                    '• **2x** <:aangcookie:1552563559953727498> ➔ **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard',
                    '• **2x** <:aangcookie:1552563559953727498> ➔ **1x** <:RareSpiritBadge:1552240841471295589> Rare Spirit Badge',
                    '• **2x** <:aangcookie:1552563559953727498> ➔ **1x** <:SilverParchment:1552249257334145044> Silver Scroll',
                    '• **8x** <:aangcookie:1552563559953727498> ➔ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard',
                    '• **10x** <:aangcookie:1552563559953727498> ➔ **1x** <:ResetTalents:1552248332011970711> Reset Talents',
                    '• **10x** <:aangcookie:1552563559953727498> ➔ **1x** <:GoldenParchment:1552241998931427349> Golden Scroll',
                    '• **30x** <:aangcookie:1552563559953727498> ➔ **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard',
                    '• **30x** <:aangcookie:1552563559953727498> ➔ **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge'
                ]
            }
        ]
    },
    'dear-fellow-lotus': {
        'id': 'dear-fellow-lotus',
        'name': 'Dear Fellow Lotus',
        'description': 'Obtain Lotus Tiles with various missions.',
        'duration': 7,
        'repeat': 'Unregularly',
        'start_date': '2026-09-17',
        'seed_start_date': None,
        'image': "lotus.png",
        'disclaimer': None,
        'tips': [],
        'guide': [
            '🪷 Goals remain open for the entire duration of the event, so you\'ll naturally reach most of them if you play daily.',
            '🪷 Since the event lasts 7 days, you\'ll meet the Mystic Ore goals from your free Ores.',
            '🪷 Collect all your free Scrolls before completing the remaining scroll goals.',
            '└ Potential synergy: completing the scroll goals of other events.',
            '🪷 Try to align using speedups with a power-up/speedup event.',
            '🪷 If you\'re a F2P/low spender, only meet the gem goals if you can get Lucky Tickets.',
            '└ You don\'t have to use the Lucky Tickets, they stay in your inventory.'
        ],
        'informations': [],
        'details_lines': [
            '1. Complete goals to collect Lotus Tiles.',
            '└ More goals will be presented at 00:00 UTC for 5 days.',
            '2. Exchange Lotus Tiles at the Grand Lotus Store for amazing rewards.'
        ],
        'tasks': [
        {
            'title': 'Day 1 - I (Login)',
            'description': None,
            'lines': [
                    '• **Log in for 1 Day**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **10x** <:gem:1552242012663586866> Gem, **1x** <:cab:1552248868576698368> 50K Food, **1x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Log in for 2 Days**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **20x** <:gem:1552242012663586866> Gem, **2x** <:cab:1552248868576698368> 50K Food, **2x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Log in for 3 Days**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **30x** <:gem:1552242012663586866> Gem, **3x** <:cab:1552248868576698368> 50K Food, **3x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Log in for 4 Days**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **40x** <:gem:1552242012663586866> Gem, **4x** <:cab:1552248868576698368> 50K Food, **4x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Log in for 5 Days**\n└ **2x** <:LotusTile:1552971664092958840> Lotus Tile, **50x** <:gem:1552242012663586866> Gem, **5x** <:cab:1552248868576698368> 50K Food, **5x** <:wood:1552248876176637993> 50K Wood'
            ]
        },
        {
            'title': 'Day 1 - II (Mystic Ore)',
            'description': None,
            'lines': [
                    '• **Use Mystic Ore at the Forge 1 time**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **1x** <:PurifiedEssence:1552248318329884732> Purified Essence, **100x** <:VerdantSplinter:1552248305029742604> Verdant Splinter, **100x** <:forgecoin:1552248860754313266> Forge Coin',
                    '',
                    '• **Use Mystic Ore at the Forge 2 times**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **1x** <:PurifiedEssence:1552248318329884732> Purified Essence, **150x** <:VerdantSplinter:1552248305029742604> Verdant Splinter, **150x** <:forgecoin:1552248860754313266> Forge Coin',
                    '',
                    '• **Use Mystic Ore at the Forge 4 times**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **1x** <:PurifiedEssence:1552248318329884732> Purified Essence, **200x** <:VerdantSplinter:1552248305029742604> Verdant Splinter, **200x** <:forgecoin:1552248860754313266> Forge Coin',
                    '',
                    '• **Use Mystic Ore at the Forge 6 times**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **2x** <:PurifiedEssence:1552248318329884732> Purified Essence, **300x** <:VerdantSplinter:1552248305029742604> Verdant Splinter, **300x** <:forgecoin:1552248860754313266> Forge Coin'
            ]
        },
        {
            'title': 'Day 1 - III (Expedition)',
            'description': None,
            'lines': [
                    '• **Complete 10 Expedition missions**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **1x** <:potion:1552249662960836678> AP Potion 200, **1x** <:cab:1552248868576698368> 50K Food, **1x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Complete 20 Expedition missions**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **2x** <:potion:1552249662960836678> AP Potion 200, **2x** <:cab:1552248868576698368> 50K Food, **2x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Complete 30 Expedition missions**\n└ **2x** <:LotusTile:1552971664092958840> Lotus Tile, **3x** <:potion:1552249662960836678> AP Potion 200, **3x** <:cab:1552248868576698368> 50K Food, **3x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Complete 40 Expedition missions**\n└ **2x** <:LotusTile:1552971664092958840> Lotus Tile, **1x** <:potion:1552249662960836678> AP Potion 600, **4x** <:cab:1552248868576698368> 50K Food, **4x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Complete 60 Expedition missions**\n└ **3x** <:LotusTile:1552971664092958840> Lotus Tile, **2x** <:potion:1552249662960836678> AP Potion 600, **5x** <:cab:1552248868576698368> 50K Food, **5x** <:wood:1552248876176637993> 50K Wood'
            ]
        },
        {
            'title': 'Day 2 - I (Shattered Skulls)',
            'description': None,
            'lines': [
                    '• **Defeat Shattered Skulls 10 times**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **20x** <:gem:1552242012663586866> Gem, **1x** <:cab:1552248868576698368> 50K Food, **1x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Defeat Shattered Skulls 20 times**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **40x** <:gem:1552242012663586866> Gem, **2x** <:cab:1552248868576698368> 50K Food, **2x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Defeat Shattered Skulls 30 times**\n└ **2x** <:LotusTile:1552971664092958840> Lotus Tile, **60x** <:gem:1552242012663586866> Gem, **3x** <:cab:1552248868576698368> 50K Food, **3x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Defeat Shattered Skulls 40 times**\n└ **2x** <:LotusTile:1552971664092958840> Lotus Tile, **80x** <:gem:1552242012663586866> Gem, **4x** <:cab:1552248868576698368> 50K Food, **4x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Defeat Shattered Skulls 50 times**\n└ **3x** <:LotusTile:1552971664092958840> Lotus Tile, **100x** <:gem:1552242012663586866> Gem, **5x** <:cab:1552248868576698368> 50K Food, **5x** <:wood:1552248876176637993> 50K Wood'
            ]
        },
        {
            'title': 'Day 2 - II (Trading Post)',
            'description': None,
            'lines': [
                    '• **Purchase items at the Trading Post 10 times**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **5x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **5x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **5x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                    '',
                    '• **Purchase items at the Trading Post 20 times**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **10x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **10x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **10x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                    '',
                    '• **Purchase items at the Trading Post 30 times**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **15x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **15x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **15x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                    '',
                    '• **Purchase items at the Trading Post 40 times**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **20x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **20x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **20x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup'
            ]
        },
        {
            'title': 'Day 2 - III (Recruitment)',
            'description': None,
            'lines': [
                    '• **Recruit 5,000 Tier 2 or Higher Benders**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **1x** <:RandomTeleportation:1552957727125405766> Random City Relocation, **1x** <:cab:1552248868576698368> 50K Food, **1x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Recruit 10,000 Tier 2 or Higher Benders**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **2x** <:RandomTeleportation:1552957727125405766> Random City Relocation, **2x** <:cab:1552248868576698368> 50K Food, **2x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Recruit 20,000 Tier 2 or Higher Benders**\n└ **2x** <:LotusTile:1552971664092958840> Lotus Tile, **1x** <:TerritorialTeleportation:1552248325250613292> Territorial City Relocation, **3x** <:cab:1552248868576698368> 50K Food, **3x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Recruit 30,000 Tier 2 or Higher Benders**\n└ **2x** <:LotusTile:1552971664092958840> Lotus Tile, **2x** <:TerritorialTeleportation:1552248325250613292> Territorial City Relocation, **4x** <:cab:1552248868576698368> 50K Food, **4x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Recruit 40,000 Tier 2 or Higher Benders**\n└ **3x** <:LotusTile:1552971664092958840> Lotus Tile, **1x** <:TerritorialTeleportation:1552248325250613292> City Relocation, **5x** <:cab:1552248868576698368> 50K Food, **5x** <:wood:1552248876176637993> 50K Wood'
            ]
        },
        {
            'title': 'Day 3 - I (Field resources)',
            'description': None,
            'lines': [
                    '• **Gather 300,000 Resources from the Field**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:cab:1552248868576698368> 50K Food, **1x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Gather 600,000 Resources from the Field**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **2x** <:GoldenParchment:1552241998931427349> Golden Scroll, **2x** <:cab:1552248868576698368> 50K Food, **2x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Gather 900,000 Resources from the Field**\n└ **2x** <:LotusTile:1552971664092958840> Lotus Tile, **3x** <:GoldenParchment:1552241998931427349> Golden Scroll, **3x** <:cab:1552248868576698368> 50K Food, **3x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Gather 1,200,000 Resources from the Field**\n└ **2x** <:LotusTile:1552971664092958840> Lotus Tile, **4x** <:GoldenParchment:1552241998931427349> Golden Scroll, **4x** <:cab:1552248868576698368> 50K Food, **4x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Gather 1,500,000 Resources from the Field**\n└ **3x** <:LotusTile:1552971664092958840> Lotus Tile, **5x** <:GoldenParchment:1552241998931427349> Golden Scroll, **5x** <:cab:1552248868576698368> 50K Food, **5x** <:wood:1552248876176637993> 50K Wood'
            ]
        },
        {
            'title': 'Day 3 - II (Arena)',
            'description': None,
            'lines': [
                    '• **Win 5 Arena battles**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **1x** <:mysticalore:1552242019248640043> Mystic Ore, **1x** <:cab:1552248868576698368> 50K Food, **1x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Win 10 Arena battles**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **1x** <:mysticalore:1552242019248640043> Mystic Ore, **2x** <:cab:1552248868576698368> 50K Food, **2x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Win 15 Arena battles**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **1x** <:mysticalore:1552242019248640043> Mystic Ore, **3x** <:cab:1552248868576698368> 50K Food, **3x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Win 20 Arena battles**\n└ **2x** <:LotusTile:1552971664092958840> Lotus Tile, **2x** <:mysticalore:1552242019248640043> Mystic Ore, **4x** <:cab:1552248868576698368> 50K Food, **4x** <:wood:1552248876176637993> 50K Wood'
            ]
        },
        {
            'title': 'Day 3 - III (Scrolls)',
            'description': None,
            'lines': [
                    '• **Use any Scroll 10 times**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **1x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **1x** <:cab:1552248868576698368> 50K Food, **1x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Use any Scroll 20 times**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **2x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **2x** <:cab:1552248868576698368> 50K Food, **2x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Use any Scroll 30 times**\n└ **2x** <:LotusTile:1552971664092958840> Lotus Tile, **3x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **3x** <:cab:1552248868576698368> 50K Food, **3x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Use any Scroll 40 times**\n└ **2x** <:LotusTile:1552971664092958840> Lotus Tile, **4x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **4x** <:cab:1552248868576698368> 50K Food, **4x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Use any Scroll 50 times**\n└ **3x** <:LotusTile:1552971664092958840> Lotus Tile, **5x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **5x** <:cab:1552248868576698368> 50K Food, **5x** <:wood:1552248876176637993> 50K Wood'
            ]
        },
        {
            'title': 'Day 4 - I (Fortress)',
            'description': None,
            'lines': [
                    '• **Destroy Shattered Skulls\' Fortress 1 time**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **5x** <:SealOfSolidarity:1552955321084018770> Seal of Solidarity, **1x** <:cab:1552248868576698368> 50K Food, **1x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Destroy Shattered Skulls\' Fortress 2 times**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **10x** <:SealOfSolidarity:1552955321084018770> Seal of Solidarity, **2x** <:cab:1552248868576698368> 50K Food, **2x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Destroy Shattered Skulls\' Fortress 3 times**\n└ **2x** <:LotusTile:1552971664092958840> Lotus Tile, **15x** <:SealOfSolidarity:1552955321084018770> Seal of Solidarity, **3x** <:cab:1552248868576698368> 50K Food, **3x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Destroy Shattered Skulls\' Fortress 5 times**\n└ **2x** <:LotusTile:1552971664092958840> Lotus Tile, **20x** <:SealOfSolidarity:1552955321084018770> Seal of Solidarity, **4x** <:cab:1552248868576698368> 50K Food, **4x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Destroy Shattered Skulls\' Fortress 10 times**\n└ **3x** <:LotusTile:1552971664092958840> Lotus Tile, **25x** <:SealOfSolidarity:1552955321084018770> Seal of Solidarity, **5x** <:cab:1552248868576698368> 50K Food, **5x** <:wood:1552248876176637993> 50K Wood'
            ]
        },
        {
            'title': 'Day 4 - II (Alliance help)',
            'description': None,
            'lines': [
                    '• **Help alliance members 5 times**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **1x** <:potion:1552249662960836678> AP Potion 100, **1x** <:cab:1552248868576698368> 50K Food, **1x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Help alliance members 10 times**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **2x** <:potion:1552249662960836678> AP Potion 100, **2x** <:cab:1552248868576698368> 50K Food, **2x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Help alliance members 15 times**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **3x** <:potion:1552249662960836678> AP Potion 100, **3x** <:cab:1552248868576698368> 50K Food, **3x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Help alliance members 20 times**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **5x** <:potion:1552249662960836678> AP Potion 100, **4x** <:cab:1552248868576698368> 50K Food, **4x** <:wood:1552248876176637993> 50K Wood'
            ]
        },
        {
            'title': 'Day 4 - III (Research donations)',
            'description': None,
            'lines': [
                    '• **Donate to alliance research 10 times**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:cab:1552248868576698368> 50K Food, **1x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Donate to alliance research 30 times**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **2x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **2x** <:cab:1552248868576698368> 50K Food, **2x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Donate to alliance research 50 times**\n└ **2x** <:LotusTile:1552971664092958840> Lotus Tile, **3x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **3x** <:cab:1552248868576698368> 50K Food, **3x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Donate to alliance research 70 times**\n└ **2x** <:LotusTile:1552971664092958840> Lotus Tile, **4x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **4x** <:cab:1552248868576698368> 50K Food, **4x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Donate to alliance research 100 times**\n└ **3x** <:LotusTile:1552971664092958840> Lotus Tile, **5x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:cab:1552248868576698368> 50K Food, **5x** <:wood:1552248876176637993> 50K Wood'
            ]
        },
        {
            'title': 'Day 5 - I (Speedups)',
            'description': None,
            'lines': [
                    '• **Use Speedup 500m**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **1x** <:PurifiedEssence:1552248318329884732> Purified Essence, **100x** <:VerdantSplinter:1552248305029742604> Verdant Splinter, **100x** <:forgecoin:1552248860754313266> Forge Coin',
                    '',
                    '• **Use Speedup 1,000m**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **1x** <:PurifiedEssence:1552248318329884732> Purified Essence, **150x** <:VerdantSplinter:1552248305029742604> Verdant Splinter, **150x** <:forgecoin:1552248860754313266> Forge Coin',
                    '',
                    '• **Use Speedup 1,500m**\n└ **2x** <:LotusTile:1552971664092958840> Lotus Tile, **1x** <:PurifiedEssence:1552248318329884732> Purified Essence, **200x** <:VerdantSplinter:1552248305029742604> Verdant Splinter, **200x** <:forgecoin:1552248860754313266> Forge Coin',
                    '',
                    '• **Use Speedup 2,000m**\n└ **2x** <:LotusTile:1552971664092958840> Lotus Tile, **2x** <:PurifiedEssence:1552248318329884732> Purified Essence, **250x** <:VerdantSplinter:1552248305029742604> Verdant Splinter, **250x** <:forgecoin:1552248860754313266> Forge Coin',
                    '',
                    '• **Use Speedup 3,000m**\n└ **3x** <:LotusTile:1552971664092958840> Lotus Tile, **3x** <:PurifiedEssence:1552248318329884732> Purified Essence, **300x** <:VerdantSplinter:1552248305029742604> Verdant Splinter, **300x** <:forgecoin:1552248860754313266> Forge Coin'
            ]
        },
        {
            'title': 'Day 5 - II (Airships)',
            'description': None,
            'lines': [
                    '• **Send airship 2 times**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **1x** 🎲 Airship Reorganizer, **1x** <:cab:1552248868576698368> 50K Food, **1x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Send airship 5 times**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **2x** 🎲 Airship Reorganizer, **3x** <:cab:1552248868576698368> 50K Food, **3x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Successfully raid other airships 2 times**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **1x** 🎲 Airship Reorganizer, **1x** <:cab:1552248868576698368> 50K Food, **1x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Successfully raid other airships 5 times**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **2x** 🎲 Airship Reorganizer, **3x** <:cab:1552248868576698368> 50K Food, **3x** <:wood:1552248876176637993> 50K Wood'
            ]
        },
        {
            'title': 'Day 5 - III (Gems)',
            'description': None,
            'lines': [
                    '• **Use 500 Gems**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **1x** <:mysticalore:1552242019248640043> Mystic Ore, **1x** <:cab:1552248868576698368> 50K Food, **1x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Use 1,000 Gems**\n└ **1x** <:LotusTile:1552971664092958840> Lotus Tile, **1x** <:mysticalore:1552242019248640043> Mystic Ore, **2x** <:cab:1552248868576698368> 50K Food, **2x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Use 1,500 Gems**\n└ **2x** <:LotusTile:1552971664092958840> Lotus Tile, **1x** <:mysticalore:1552242019248640043> Mystic Ore, **3x** <:cab:1552248868576698368> 50K Food, **3x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Use 2,000 Gems**\n└ **2x** <:LotusTile:1552971664092958840> Lotus Tile, **2x** <:mysticalore:1552242019248640043> Mystic Ore, **4x** <:cab:1552248868576698368> 50K Food, **4x** <:wood:1552248876176637993> 50K Wood',
                    '',
                    '• **Use 3,000 Gems**\n└ **3x** <:LotusTile:1552971664092958840> Lotus Tile, **3x** <:mysticalore:1552242019248640043> Mystic Ore, **5x** <:cab:1552248868576698368> 50K Food, **5x** <:wood:1552248876176637993> 50K Wood'
            ]
        }
        ],
        'rewards': []
    },
    'desert-troublemakers': {
        'id': 'desert-troublemakers',
        'name': 'Desert Troublemakers',
        'description': 'Defeat Scorched Skulls!',
        'duration': 3,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': {
            'SEED_A': '2026-04-03',
            'SEED_B': '2026-04-06',
            'SEED_C': '2026-03-30'
        },
        'image': 'dt.png',
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [],
        'guide': [
            '🌵 Fight the enemies together with fellow alliance members to save AP and boost your power!',
            '└ This only works when you are fighting the **same difficulty**!',
            '🌵 These enemies give a lot of XP. Use it to level up your heroes!',
            '🌵 Save up your AP potions when you see this event show up in the calendar.',
            '└ Need more? AP potions are available in the VIP shop and the trading post, and can be obtained or raided from green airships.',
            '🌵 **Remember to collect additional rewards the day after the event ends!**'
        ],
        'informations': [
            'Before starting this event, you have to select a difficulty. You cannot change the difficulty afterward.'
        ],
        'details_lines': [
            'In Desert Troublemakers you need to defeat **50** "special" enemies called Scorched Skulls.',
            '1. Scorched Skulls don\'t count as Shattered Skulls.',
            '2. Scorched Skulls take the same amount of AP as expedition enemies (**100 AP**).',
            '3. You can search for them on the map through the event page.',
            '4. After the event ends, you can claim additional rewards based on the highest level of Scorched defeated during the event. Be sure to claim your rewards before the event period is over!'
        ],
        'tasks': [
            {
                'title': 'Easy Difficulty',
                'description': None,
                'lines': [
                    '• **Reach Level 10**\n└ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **200x** AP, **60m** <:Accelerator:1552248439260315729> Speedup',
                    '',
                    '• **Reach Level 20**\n└ **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **2x** <:SilverParchment:1552249257334145044> Silver Scroll, **200x** AP, **60m** <:Accelerator:1552248439260315729> Speedup',
                    '',
                    '• **Reach Level 30**\n└ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **200x** AP, **60m** <:Accelerator:1552248439260315729> Speedup',
                    '',
                    '• **Reach Level 40**\n└ **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **200x** AP, **60m** <:Accelerator:1552248439260315729> Speedup',
                    '',
                    '• **Reach Level 50**\n└ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **2x** <:GoldenParchment:1552241998931427349> Golden Scroll, **200x** AP, **60m** <:Accelerator:1552248439260315729> Speedup'
                ]
            },
            {
                'title': 'Normal Difficulty',
                'description': None,
                'lines': [
                    '• **Reach Level 10**\n└ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **200x** AP, **60m** <:Accelerator:1552248439260315729> Speedup',
                    '',
                    '• **Reach Level 20**\n└ **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **2x** <:SilverParchment:1552249257334145044> Silver Scroll, **200x** AP, **60m** <:Accelerator:1552248439260315729> Speedup',
                    '',
                    '• **Reach Level 30**\n└ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **200x** AP, **60m** <:Accelerator:1552248439260315729> Speedup',
                    '',
                    '• **Reach Level 40**\n└ **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **200x** AP, **60m** <:Accelerator:1552248439260315729> Speedup',
                    '',
                    '• **Reach Level 50**\n└ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **3x** <:GoldenParchment:1552241998931427349> Golden Scroll, **200x** AP, **60m** <:Accelerator:1552248439260315729> Speedup'
                ]
            },
            {
                'title': 'Hard / Nightmare Difficulty',
                'description': None,
                'lines': [
                    '• **Reach Level 10**\n└ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:mysticalore:1552242019248640043> Mystic Orb, **200x** AP, **60m** <:Accelerator:1552248439260315729> Speedup',
                    '',
                    '• **Reach Level 20**\n└ **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **1x** <:mysticalore:1552242019248640043> Mystic Orb, **200x** AP, **60m** <:Accelerator:1552248439260315729> Speedup',
                    '',
                    '• **Reach Level 30**\n└ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **2x** <:mysticalore:1552242019248640043> Mystic Orb, **200x** AP, **60m** <:Accelerator:1552248439260315729> Speedup',
                    '',
                    '• **Reach Level 40**\n└ **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **2x** <:mysticalore:1552242019248640043> Mystic Orb, **200x** AP, **60m** <:Accelerator:1552248439260315729> Speedup',
                    '',
                    '• **Reach Level 50**\n└ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **3x** <:mysticalore:1552242019248640043> Mystic Orb, **200x** AP, **60m** <:Accelerator:1552248439260315729> Speedup'
                ]
            },
            {
                'title': 'Hell Difficulty',
                'description': None,
                'lines': [
                    '• **Reach Level 10**\n└ **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **1x** <:mysticalore:1552242019248640043> Mystic Orb, **200x** AP, **60min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,627 Gems',
                    '',
                    '• **Reach Level 20**\n└ **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **1x** <:mysticalore:1552242019248640043> Mystic Orb, **200x** AP, **60min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,327 Gems',
                    '',
                    '• **Reach Level 30**\n└ **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **2x** <:mysticalore:1552242019248640043> Mystic Orb, **400x** AP, **120min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~2,253 Gems',
                    '',
                    '• **Reach Level 40**\n└ **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **2x** <:mysticalore:1552242019248640043> Mystic Orb, **400x** AP, **120min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,953 Gems',
                    '',
                    '• **Reach Level 50**\n└ **3x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **3x** <:mysticalore:1552242019248640043> Mystic Orb, **600x** AP, **180min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~4,880 Gems'
                ]
            }
        ],
        'rewards': [
            {
                'title': 'Easy Difficulty (Level 50 Completion)',
                'description': 'Overall reward for finishing Level 50 on Easy difficulty.',
                'lines': [
                    '• Reach Level **50** ➔ **5x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **5x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **1,500min** <:Accelerator:1552248439260315729> Speedup, **50x** <:RewardChest:1552248338642894898> Lv.2 Custom Resource Chest'
                ]
            },
            {
                'title': 'Normal Difficulty (Level 50 Completion)',
                'description': 'Overall reward for finishing Level 50 on Normal difficulty.',
                'lines': [
                    '• Reach Level **50** ➔ **7x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **7x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **1,750min** <:Accelerator:1552248439260315729> Speedup, **50x** <:RewardChest:1552248338642894898> Lv.2 Custom Resource Chest'
                ]
            },
            {
                'title': 'Hard Difficulty (Level 50 Completion)',
                'description': 'Overall reward for finishing Level 50 on Hard difficulty.',
                'lines': [
                    '• Reach Level **50** ➔ **10x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **10x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **2,000min** <:Accelerator:1552248439260315729> Speedup, **150x** <:RewardChest:1552248338642894898> Lv.2 Custom Resource Chest'
                ]
            },
            {
                'title': 'Nightmare Difficulty (Level 50 Completion)',
                'description': 'Overall reward for finishing Level 50 on Nightmare difficulty.',
                'lines': [
                    '• Reach Level **50** ➔ **12x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **12x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **2,250min** <:Accelerator:1552248439260315729> Speedup, **200x** <:RewardChest:1552248338642894898> Lv.2 Custom Resource Chest'
                ]
            },
            {
                'title': 'Hell Difficulty (Level 50 Completion)',
                'description': 'Overall reward for finishing Level 50 on Hell difficulty.',
                'lines': [
                    '• Reach Level **50** ➔ **15x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **15x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **2,500min** <:Accelerator:1552248439260315729> Speedup, **250x** <:RewardChest:1552248338642894898> Lv.2 Custom Resource Chest'
                ]
            }
        ]
    },
    'unalaq_pass': {
        'id': 'unalaq_pass',
        'name': 'Unalaq Pass',
        'description': 'Collect Pass Points to earn Unalaq.',
        'duration': 5,
        'repeat': 0,
        'start_date': None,
        'seed_start_date': None,
        'image': "unalaq.png",
        'disclaimer': None,
        'tips': [],
        'informations': [
            'Unlike most events, tasks must be completed on the same day they become available.'
        ],
        'details_lines': [
            'Clear the missions assigned to each day and earn Pass Points to use in the **Unalaq Pass**!',
            '1. The event runs for a total of 5 days.',
            '2. Missions are limited each day.',
            '3. Only missions unlocked on the current day can be completed.',
            '4. Missions from previous days cannot be completed.',
            '5. Pass Points earned from clearing missions can be used in **[Unalaq Pass]**'
        ],
        'tasks': [
            {
                'title': 'Day 1',
                'description': None,
                'lines': [
                    '• **Defeat 20 Shattered Skulls**\n└ **30x** 🎫 Unalaq Pass Points',
                    '',
                    '• **Recruit 8,000 Tier 3 or Higher Benders**\n└ **40x** 🎫 Unalaq Pass Points',
                    '',
                    '• **Donate 30 times to alliance research**\n└ **20x** 🎫 Unalaq Pass Points',
                    '',
                    '• **Use 10 scrolls**\n└ **30x** 🎫 Unalaq Pass Points',
                    '',
                    '• **Complete 10 Expedition missions**\n└ **30x** 🎫 Unalaq Pass Points'
                ]
            },
            {
                'title': 'Day 2',
                'description': None,
                'lines': [
                    '• **Gather 500,000 Resources from the Field**\n└ **20x** 🎫 Unalaq Pass Points',
                    '',
                    '• **Recruit 8,000 Tier 3 or Higher Benders**\n└ **40x** 🎫 Unalaq Pass Points',
                    '',
                    "• **Destroy 5 Shattered Skulls' Fortresses**\n└ **30x** 🎫 Unalaq Pass Points",
                    '',
                    '• **Participate in 5 arena fights**\n└ **30x** 🎫 Unalaq Pass Points',
                    '',
                    '• **Use 1,000 AP**\n└ **30x** 🎫 Unalaq Pass Points'
                ]
            },
            {
                'title': 'Day 3',
                'description': None,
                'lines': [
                    '• **Defeat 20 Shattered Skulls**\n└ **30x** 🎫 Unalaq Pass Points',
                    '',
                    '• **Recruit 8,000 Tier 3 or Higher Benders**\n└ **40x** 🎫 Unalaq Pass Points',
                    '',
                    '• **Donate 30 times to alliance research**\n└ **20x** 🎫 Unalaq Pass Points',
                    '',
                    '• **Send 4 airships**\n└ **30x** 🎫 Unalaq Pass Points',
                    '',
                    '• **Purchase 20 items at the Trading Post**\n└ **30x** 🎫 Unalaq Pass Points'
                ]
            },
            {
                'title': 'Day 4',
                'description': None,
                'lines': [
                    '• **Gather 500,000 Resources in the City**\n└ **20x** 🎫 Unalaq Pass Points',
                    '',
                    '• **Recruit 8,000 Tier 3 or Higher Benders**\n└ **40x** 🎫 Unalaq Pass Points',
                    '',
                    "• **Destroy 5 Shattered Skulls' Fortresses**\n└ **30x** 🎫 Unalaq Pass Points",
                    '',
                    '• **Participate in 5 arena fights**\n└ **30x** 🎫 Unalaq Pass Points',
                    '',
                    '• **Use 1,000min of Speedup**\n└ **30x** 🎫 Unalaq Pass Points'
                ]
            },
            {
                'title': 'Day 5',
                'description': None,
                'lines': [
                    '• **Defeat 20 Shattered Skulls**\n└ **30x** 🎫 Unalaq Pass Points',
                    '',
                    '• **Recruit 8,000 Tier 3 or Higher Benders**\n└ **40x** 🎫 Unalaq Pass Points',
                    '',
                    '• **Donate 30 times to alliance research**\n└ **20x** 🎫 Unalaq Pass Points',
                    '',
                    '• **Clear Avatar Trail 1 time**\n└ **30x** 🎫 Unalaq Pass Points',
                    '',
                    '• **Use 500 <:gem:1552242012663586866> Gems**\n└ **50x** 🎫 Unalaq Pass Points'
                ]
            }
        ],
        'rewards': [
            {
                'title': 'Unalaq Pass',
                'description': None,
                'lines': [
                    '• **1** | 5 Unalaq Pass Points | **5x** 🎫 Unalaq Pass Points',
                    '• **2** | 5 Unalaq Pass Points | **10x** 🎫 Unalaq Pass Points',
                    '• **3** | 5 Unalaq Pass Points | **15x** 🎫 Unalaq Pass Points',
                    '• **4** | 5 Unalaq Pass Points | **20x** 🎫 Unalaq Pass Points',
                    '• **5** | 10 Unalaq Pass Points | **30x** 🎫 Unalaq Pass Points',
                    '• **6** | 10 Unalaq Pass Points | **40x** 🎫 Unalaq Pass Points',
                    '• **7** | 10 Unalaq Pass Points | **50x** 🎫 Unalaq Pass Points',
                    '• **8** | 10 Unalaq Pass Points | **60x** 🎫 Unalaq Pass Points',
                    '• **9** | 15 Unalaq Pass Points | **75x** 🎫 Unalaq Pass Points',
                    '• **10** | 15 Unalaq Pass Points | **90x** 🎫 Unalaq Pass Points',
                    '• **11** | 15 Unalaq Pass Points | **105x** 🎫 Unalaq Pass Points',
                    '• **12** | 15 Unalaq Pass Points | **120x** 🎫 Unalaq Pass Points',
                    '• **13** | 20 Unalaq Pass Points | **140x** 🎫 Unalaq Pass Points',
                    '• **14** | 20 Unalaq Pass Points | **160x** 🎫 Unalaq Pass Points',
                    '• **15** | 20 Unalaq Pass Points | **180x** 🎫 Unalaq Pass Points',
                    '• **16** | 20 Unalaq Pass Points | **200x** 🎫 Unalaq Pass Points',
                    '• **17** | 25 Unalaq Pass Points | **225x** 🎫 Unalaq Pass Points',
                    '• **18** | 25 Unalaq Pass Points | **250x** 🎫 Unalaq Pass Points',
                    '• **19** | 25 Unalaq Pass Points | **275x** 🎫 Unalaq Pass Points',
                    '• **20** | 25 Unalaq Pass Points | **300x** 🎫 Unalaq Pass Points'
                ]
            }
        ]
    },
    'unavaatu-mutli': {
        'id': 'unavaatu-mutli',
        'name': 'Furious UnaVaatu',
        'description': 'Defeat Furious UnaVaatu!',
        'duration': 2,
        'repeat': 7,
        'start_date': '2026-05-04',
        'seed_start_date': None,
        'image': 'unavaatu.png',
        'disclaimer': None,
        'tips': [],
        'informations': [
            'Rotation: **Water ➔ Earth ➔ Fire ➔ Air**'
        ],
        'details_lines': [
            "Challenge 'Furious UnaVaatu', a powerful interdimensional threat on a whole different level. Challenge the weekly Battlegrounds with the favored Bending Arts to achieve higher points.",
            '',
            '**[Schedule]**',
            "1. UnaVaatu's Sanctuary is held weekly and can be challenged every **Monday and Tuesday**.",
            '',
            '**[Rankings]**',
            "1. Your 'Highest Damage Dealt' to UnaVaatu will be recorded in the Rankings, and you will compete against Leaders from other Worlds within the same group.",
            '2. Rankings are reset weekly. Rewards will be sent via in-game mail on Wednesdays.',
            '',
            '**[Participation Rewards]**',
            '1. You can earn Participation Rewards up to **3 times a day**.',
            '2. Participation Rewards are distributed immediately after the battle ends.',
            '',
            '**[Achievement Rewards]**',
            "1. You can obtain score achievement rewards based on the 'highest damage' dealt to UnaVaatu in battle.",
            '2. The score achievement reward for each battleground can be claimed only once.'
        ],
        'tasks': [{
            'title': None,
            'description': None,
            'lines': [
                '• **Deal 100,000 Damage to Furious UnaVaatu**\n└ **1x** 🍃 Sacred Dew, **1x** 🍎 Sacred Fruit, **5x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **1x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~275 Gems',
                '',
                '• **Deal 250,000 Damage to Furious UnaVaatu**\n└ **1x** 🍃 Sacred Dew, **1x** 🍎 Sacred Fruit, **10x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **2x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~450 Gems',
                '',
                '• **Deal 560,000 Damage to Furious UnaVaatu**\n└ **2x** 🍃 Sacred Dew, **2x** 🍎 Sacred Fruit, **15x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **3x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~725 Gems',
                '',
                '• **Deal 1,040,000 Damage to Furious UnaVaatu**\n└ **2x** 🍃 Sacred Dew, **2x** 🍎 Sacred Fruit, **20x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **4x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~900 Gems',
                '',
                '• **Deal 1,700,000 Damage to Furious UnaVaatu**\n└ **10x** 📜 Sacred Glyph, **3x** 🍃 Sacred Dew, **3x** 🍎 Sacred Fruit, **25x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **5x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~2,675 Gems',
                '',
                '• **Deal 2,560,000 Damage to Furious UnaVaatu**\n└ **3x** 🍃 Sacred Dew, **3x** 🍎 Sacred Fruit, **30x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **6x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~1,350 Gems',
                '',
                '• **Deal 3,630,000 Damage to Furious UnaVaatu**\n└ **4x** 🍃 Sacred Dew, **4x** 🍎 Sacred Fruit, **35x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **7x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~1,625 Gems',
                '',
                '• **Deal 4,920,000 Damage to Furious UnaVaatu**\n└ **4x** 🍃 Sacred Dew, **4x** 🍎 Sacred Fruit, **40x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **8x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~1,800 Gems',
                '',
                '• **Deal 6,440,000 Damage to Furious UnaVaatu**\n└ **5x** 🍃 Sacred Dew, **5x** 🍎 Sacred Fruit, **45x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **9x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~2,075 Gems',
                '',
                '• **Deal 8,220,000 Damage to Furious UnaVaatu**\n└ **15x** 📜 Sacred Glyph, **5x** 🍃 Sacred Dew, **5x** 🍎 Sacred Fruit, **50x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **10x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~4,500 Gems',
                '',
                '• **Deal 10,300,000 Damage to Furious UnaVaatu**\n└ **6x** 🍃 Sacred Dew, **6x** 🍎 Sacred Fruit, **55x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **11x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~2,525 Gems',
                '',
                '• **Deal 12,600,000 Damage to Furious UnaVaatu**\n└ **7x** 🍃 Sacred Dew, **7x** 🍎 Sacred Fruit, **60x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **12x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~2,800 Gems',
                '',
                '• **Deal 15,200,000 Damage to Furious UnaVaatu**\n└ **8x** 🍃 Sacred Dew, **8x** 🍎 Sacred Fruit, **65x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **13x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~3,075 Gems',
                '',
                '• **Deal 18,200,000 Damage to Furious UnaVaatu**\n└ **9x** 🍃 Sacred Dew, **9x** 🍎 Sacred Fruit, **70x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **14x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~3,350 Gems',
                '',
                '• **Deal 21,500,000 Damage to Furious UnaVaatu**\n└ **20x** 📜 Sacred Glyph, **10x** 🍃 Sacred Dew, **10x** 🍎 Sacred Fruit, **75x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **15x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~6,625 Gems',
                '',
                '• **Deal 25,200,000 Damage to Furious UnaVaatu**\n└ **11x** 🍃 Sacred Dew, **11x** 🍎 Sacred Fruit, **80x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **16x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~3,900 Gems',
                '',
                '• **Deal 29,300,000 Damage to Furious UnaVaatu**\n└ **12x** 🍃 Sacred Dew, **12x** 🍎 Sacred Fruit, **85x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **17x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~4,175 Gems',
                '',
                '• **Deal 33,800,000 Damage to Furious UnaVaatu**\n└ **13x** 🍃 Sacred Dew, **13x** 🍎 Sacred Fruit, **90x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **18x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~4,450 Gems',
                '',
                '• **Deal 38,800,000 Damage to Furious UnaVaatu**\n└ **14x** 🍃 Sacred Dew, **14x** 🍎 Sacred Fruit, **95x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **19x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~4,725 Gems',
                '',
                '• **Deal 44,300,000 Damage to Furious UnaVaatu**\n└ **30x** 📜 Sacred Glyph, **15x** 🍃 Sacred Dew, **15x** 🍎 Sacred Fruit, **100x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **20x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~9,500 Gems',
                '',
                '• **Deal 50,300,000 Damage to Furious UnaVaatu**\n└ **16x** 🍃 Sacred Dew, **16x** 🍎 Sacred Fruit, **105x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **21x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~5,275 Gems',
                '',
                '• **Deal 56,800,000 Damage to Furious UnaVaatu**\n└ **18x** 🍃 Sacred Dew, **18x** 🍎 Sacred Fruit, **110x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **22x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~5,650 Gems',
                '',
                '• **Deal 63,900,000 Damage to Furious UnaVaatu**\n└ **20x** 🍃 Sacred Dew, **20x** 🍎 Sacred Fruit, **115x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **23x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~6,025 Gems',
                '',
                '• **Deal 71,600,000 Damage to Furious UnaVaatu**\n└ **22x** 🍃 Sacred Dew, **22x** 🍎 Sacred Fruit, **120x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **24x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~6,400 Gems',
                '',
                '• **Deal 80,000,000 Damage to Furious UnaVaatu**\n└ **40x** 📜 Sacred Glyph, **24x** 🍃 Sacred Dew, **24x** 🍎 Sacred Fruit, **125x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **25x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~12,775 Gems'
            ]
        }],
        'rewards': [{
            'title': 'Overall Ranking',
            'description': None,
            'lines': [
                '• **1** ➔ **1x** 🏷️ "Savior of the Sanctuary" Name Tag, **2,000x** <:gem:1552242012663586866> Gem, **70x** 📜 Sacred Glyph, **150x** 🍃 Sacred Dew, **1,800min** <:Accelerator:1552248439260315729> Speedup, **3,000,000x** <:cab:1552248868576698368> Food, **3,000,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~1,385,800 Gems',
                '• **2** ➔ **1x** 🏷️ "Savior of the Sanctuary" Name Tag, **1,500x** <:gem:1552242012663586866> Gem, **50x** 📜 Sacred Glyph, **120x** 🍃 Sacred Dew, **1,200min** <:Accelerator:1552248439260315729> Speedup, **1,500,000x** <:cab:1552248868576698368> Food, **1,500,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~1,377,200 Gems',
                '• **3** ➔ **1x** 🏷️ "Savior of the Sanctuary" Name Tag, **1,200x** <:gem:1552242012663586866> Gem, **45x** 📜 Sacred Glyph, **100x** 🍃 Sacred Dew, **900min** <:Accelerator:1552248439260315729> Speedup, **1,200,000x** <:cab:1552248868576698368> Food, **1,200,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~1,374,250 Gems',
                '• **4-5** ➔ **1,000x** <:gem:1552242012663586866> Gem, **40x** 📜 Sacred Glyph, **80x** 🍃 Sacred Dew, **600min** <:Accelerator:1552248439260315729> Speedup, **900,000x** <:cab:1552248868576698368> Food, **900,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~13,400 Gems',
                '• **6-10** ➔ **800x** <:gem:1552242012663586866> Gem, **30x** 📜 Sacred Glyph, **60x** 🍃 Sacred Dew, **480min** <:Accelerator:1552248439260315729> Speedup, **750,000x** <:cab:1552248868576698368> Food, **750,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~10,280 Gems',
                '• **11-20** ➔ **500x** <:gem:1552242012663586866> Gem, **25x** 📜 Sacred Glyph, **50x** 🍃 Sacred Dew, **300min** <:Accelerator:1552248439260315729> Speedup, **600,000x** <:cab:1552248868576698368> Food, **600,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~8,250 Gems',
                '• **21-50** ➔ **300x** <:gem:1552242012663586866> Gem, **20x** 📜 Sacred Glyph, **40x** 🍃 Sacred Dew, **180min** <:Accelerator:1552248439260315729> Speedup, **450,000x** <:cab:1552248868576698368> Food, **450,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~6,380 Gems',
                '• **51-100** ➔ **200x** <:gem:1552242012663586866> Gem, **15x** 📜 Sacred Glyph, **30x** 🍃 Sacred Dew, **120min** <:Accelerator:1552248439260315729> Speedup, **300,000x** <:cab:1552248868576698368> Food, **300,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~4,670 Gems',
                '• **101-200** ➔ **100x** <:gem:1552242012663586866> Gem, **10x** 📜 Sacred Glyph, **20x** 🍃 Sacred Dew, **60min** <:Accelerator:1552248439260315729> Speedup, **150,000x** <:cab:1552248868576698368> Food, **150,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~2,960 Gems'
            ]
        }]
    },
    'unavaatu-single': {
        'id': 'unavaatu-single',
        'name': 'Furious UnaVaatu (Single Server)',
        'description': 'Defeat Furious UnaVaatu on your server!',
        'duration': 2,
        'repeat': 7,
        'start_date': '2026-05-04',
        'seed_start_date': None,
        'image': 'unavaatu.png',
        'disclaimer': None,
        'tips': [],
        'informations': [
            'Rotation: **Water ➔ Earth ➔ Fire ➔ Air**'
        ],
        'details_lines': [
            "Challenge 'Furious UnaVaatu', a powerful interdimensional threat on a whole different level. Challenge the weekly Battlegrounds with the favored Bending Arts to achieve higher points.",
            '',
            '**[Schedule]**',
            "1. UnaVaatu's Sanctuary is held weekly and can be challenged every **Monday and Tuesday**.",
            '',
            '**[Rankings]**',
            "1. Your 'Highest Damage Dealt' to UnaVaatu will be recorded in the Rankings, and you will compete against Leaders from your server.",
            '2. Rankings are reset weekly. Rewards will be sent via in-game mail on Wednesdays.',
            '',
            '**[Participation Rewards]**',
            '1. You can earn Participation Rewards up to **3 times a day**.',
            '2. Participation Rewards are distributed immediately after the battle ends.',
            '',
            '**[Achievement Rewards]**',
            "1. You can obtain score achievement rewards based on the 'highest damage' dealt to UnaVaatu in battle.",
            '2. The score achievement reward for each battleground can be claimed only once.'
        ],
        'tasks': [{
            'title': None,
            'description': None,
            'lines': [
                '• **Deal 100,000 Damage to Furious UnaVaatu**\n└ **1x** 🍃 Sacred Dew, **1x** 🍎 Sacred Fruit, **5x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **1x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~275 Gems',
                '',
                '• **Deal 250,000 Damage to Furious UnaVaatu**\n└ **1x** 🍃 Sacred Dew, **1x** 🍎 Sacred Fruit, **10x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **2x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~450 Gems',
                '',
                '• **Deal 560,000 Damage to Furious UnaVaatu**\n└ **2x** 🍃 Sacred Dew, **2x** 🍎 Sacred Fruit, **15x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **3x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~725 Gems',
                '',
                '• **Deal 1,040,000 Damage to Furious UnaVaatu**\n└ **2x** 🍃 Sacred Dew, **2x** 🍎 Sacred Fruit, **20x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **4x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~900 Gems',
                '',
                '• **Deal 1,700,000 Damage to Furious UnaVaatu**\n└ **10x** 📜 Sacred Glyph, **3x** 🍃 Sacred Dew, **3x** 🍎 Sacred Fruit, **25x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **5x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~2,675 Gems',
                '',
                '• **Deal 2,560,000 Damage to Furious UnaVaatu**\n└ **3x** 🍃 Sacred Dew, **3x** 🍎 Sacred Fruit, **30x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **6x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~1,350 Gems',
                '',
                '• **Deal 3,630,000 Damage to Furious UnaVaatu**\n└ **4x** 🍃 Sacred Dew, **4x** 🍎 Sacred Fruit, **35x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **7x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~1,625 Gems',
                '',
                '• **Deal 4,920,000 Damage to Furious UnaVaatu**\n└ **4x** 🍃 Sacred Dew, **4x** 🍎 Sacred Fruit, **40x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **8x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~1,800 Gems',
                '',
                '• **Deal 6,440,000 Damage to Furious UnaVaatu**\n└ **5x** 🍃 Sacred Dew, **5x** 🍎 Sacred Fruit, **45x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **9x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~2,075 Gems',
                '',
                '• **Deal 8,220,000 Damage to Furious UnaVaatu**\n└ **15x** 📜 Sacred Glyph, **5x** 🍃 Sacred Dew, **5x** 🍎 Sacred Fruit, **50x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **10x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~4,500 Gems',
                '',
                '• **Deal 10,300,000 Damage to Furious UnaVaatu**\n└ **6x** 🍃 Sacred Dew, **6x** 🍎 Sacred Fruit, **55x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **11x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~2,525 Gems',
                '',
                '• **Deal 12,600,000 Damage to Furious UnaVaatu**\n└ **7x** 🍃 Sacred Dew, **7x** 🍎 Sacred Fruit, **60x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **12x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~2,800 Gems',
                '',
                '• **Deal 15,200,000 Damage to Furious UnaVaatu**\n└ **8x** 🍃 Sacred Dew, **8x** 🍎 Sacred Fruit, **65x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **13x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~3,075 Gems',
                '',
                '• **Deal 18,200,000 Damage to Furious UnaVaatu**\n└ **9x** 🍃 Sacred Dew, **9x** 🍎 Sacred Fruit, **70x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **14x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~3,350 Gems',
                '',
                '• **Deal 21,500,000 Damage to Furious UnaVaatu**\n└ **20x** 📜 Sacred Glyph, **10x** 🍃 Sacred Dew, **10x** 🍎 Sacred Fruit, **75x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **15x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~6,625 Gems',
                '',
                '• **Deal 25,200,000 Damage to Furious UnaVaatu**\n└ **11x** 🍃 Sacred Dew, **11x** 🍎 Sacred Fruit, **80x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **16x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~3,900 Gems',
                '',
                '• **Deal 29,300,000 Damage to Furious UnaVaatu**\n└ **12x** 🍃 Sacred Dew, **12x** 🍎 Sacred Fruit, **85x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **17x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~4,175 Gems',
                '',
                '• **Deal 33,800,000 Damage to Furious UnaVaatu**\n└ **13x** 🍃 Sacred Dew, **13x** 🍎 Sacred Fruit, **90x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **18x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~4,450 Gems',
                '',
                '• **Deal 38,800,000 Damage to Furious UnaVaatu**\n└ **14x** 🍃 Sacred Dew, **14x** 🍎 Sacred Fruit, **95x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **19x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~4,725 Gems',
                '',
                '• **Deal 44,300,000 Damage to Furious UnaVaatu**\n└ **30x** 📜 Sacred Glyph, **15x** 🍃 Sacred Dew, **15x** 🍎 Sacred Fruit, **100x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **20x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~9,500 Gems',
                '',
                '• **Deal 50,300,000 Damage to Furious UnaVaatu**\n└ **16x** 🍃 Sacred Dew, **16x** 🍎 Sacred Fruit, **105x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **21x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~5,275 Gems',
                '',
                '• **Deal 56,800,000 Damage to Furious UnaVaatu**\n└ **18x** 🍃 Sacred Dew, **18x** 🍎 Sacred Fruit, **110x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **22x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~5,650 Gems',
                '',
                '• **Deal 63,900,000 Damage to Furious UnaVaatu**\n└ **20x** 🍃 Sacred Dew, **20x** 🍎 Sacred Fruit, **115x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **23x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~6,025 Gems',
                '',
                '• **Deal 71,600,000 Damage to Furious UnaVaatu**\n└ **22x** 🍃 Sacred Dew, **22x** 🍎 Sacred Fruit, **120x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **24x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~6,400 Gems',
                '',
                '• **Deal 80,000,000 Damage to Furious UnaVaatu**\n└ **40x** 📜 Sacred Glyph, **24x** 🍃 Sacred Dew, **24x** 🍎 Sacred Fruit, **125x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **25x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~12,775 Gems'
            ]
        }],
        'rewards': [{
            'title': 'Overall Ranking',
            'description': None,
            'lines': [
                '• **1** ➔ **1x** 🏷️ "Savior of the Sanctuary" Name Tag, **2,000x** <:gem:1552242012663586866> Gem, **70x** 📜 Sacred Glyph, **150x** 🍃 Sacred Dew, **1,800min** <:Accelerator:1552248439260315729> Speedup, **3,000,000x** <:cab:1552248868576698368> Food, **3,000,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~1,385,800 Gems',
                '• **2** ➔ **1x** 🏷️ "Savior of the Sanctuary" Name Tag, **1,500x** <:gem:1552242012663586866> Gem, **50x** 📜 Sacred Glyph, **120x** 🍃 Sacred Dew, **1,200min** <:Accelerator:1552248439260315729> Speedup, **1,500,000x** <:cab:1552248868576698368> Food, **1,500,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~1,377,200 Gems',
                '• **3** ➔ **1x** 🏷️ "Savior of the Sanctuary" Name Tag, **1,200x** <:gem:1552242012663586866> Gem, **45x** 📜 Sacred Glyph, **100x** 🍃 Sacred Dew, **900min** <:Accelerator:1552248439260315729> Speedup, **1,200,000x** <:cab:1552248868576698368> Food, **1,200,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~1,374,250 Gems',
                '• **4-5** ➔ **1,000x** <:gem:1552242012663586866> Gem, **40x** 📜 Sacred Glyph, **80x** 🍃 Sacred Dew, **600min** <:Accelerator:1552248439260315729> Speedup, **900,000x** <:cab:1552248868576698368> Food, **900,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~13,400 Gems',
                '• **6-10** ➔ **800x** <:gem:1552242012663586866> Gem, **30x** 📜 Sacred Glyph, **60x** 🍃 Sacred Dew, **480min** <:Accelerator:1552248439260315729> Speedup, **750,000x** <:cab:1552248868576698368> Food, **750,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~10,280 Gems',
                '• **11-20** ➔ **500x** <:gem:1552242012663586866> Gem, **25x** 📜 Sacred Glyph, **50x** 🍃 Sacred Dew, **300min** <:Accelerator:1552248439260315729> Speedup, **600,000x** <:cab:1552248868576698368> Food, **600,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~8,250 Gems',
                '• **21-50** ➔ **300x** <:gem:1552242012663586866> Gem, **20x** 📜 Sacred Glyph, **40x** 🍃 Sacred Dew, **180min** <:Accelerator:1552248439260315729> Speedup, **450,000x** <:cab:1552248868576698368> Food, **450,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~6,380 Gems',
                '• **51-100** ➔ **200x** <:gem:1552242012663586866> Gem, **15x** 📜 Sacred Glyph, **30x** 🍃 Sacred Dew, **120min** <:Accelerator:1552248439260315729> Speedup, **300,000x** <:cab:1552248868576698368> Food, **300,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~4,670 Gems',
                '• **101-200** ➔ **100x** <:gem:1552242012663586866> Gem, **10x** 📜 Sacred Glyph, **20x** 🍃 Sacred Dew, **60min** <:Accelerator:1552248439260315729> Speedup, **150,000x** <:cab:1552248868576698368> Food, **150,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~2,960 Gems'
            ]
        }]
    },
    'way-to-harmony': {
        'id': 'way-to-harmony',
        'name': 'Way to Harmony',
        'description': 'Acquire Coins of Harmony by clearing challenging missions!',
        'duration': 5,
        'repeat': 28,
        'start_date': None,
        'seed_start_date': None,
        'image': "wth.png",
        'disclaimer': None,
        'tips': [],
        'guide': [
            '🌄 Each day\'s goals are only available for **24 hours**, so don\'t miss them!',
            '🌄 Spend your Coins of Harmony in the shop at the top of the events panel.',
            '└ Prioritise Legendary Spirit Shards and Badges.',
            '└ Token event shops are the cheapest place to get hero talent reset items.',
            '└ Any leftover tokens are saved and can be used next time.'
        ],
        'informations': [],
        'details_lines': [
            '1. Complete goals to collect Coins of Harmony.',
            '└ Different goals will be presented at 00:00 UTC each day.',
            '2. Exchange Coins of Harmony at the Coins of Harmony Exchange for amazing rewards.'
        ],
        'tasks': [
        {
            'title': 'Day 1',
            'description': None,
            'lines': [
                    '• **Recruit 1,000 Benders**\n└ **1x** <:CoinOfHarmony:1552960298674163825> Coin of Harmony, **1x** <:XP:1552249667977478174> 5,000 EXP, **1x** <:cab:1552248868576698368> 10K Food, **1x** <:wood:1552248876176637993> 10K Wood, **1x** <:stone:1552248885311832064> 10K Stone',
                    '',
                    '• **Recruit 3,000 Benders**\n└ **2x** <:CoinOfHarmony:1552960298674163825> Coin of Harmony, **2x** <:XP:1552249667977478174> 5,000 EXP, **2x** <:cab:1552248868576698368> 10K Food, **2x** <:wood:1552248876176637993> 10K Wood, **2x** <:stone:1552248885311832064> 10K Stone',
                    '',
                    '• **Recruit 6,000 Benders**\n└ **3x** <:CoinOfHarmony:1552960298674163825> Coin of Harmony, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **1x** <:cab:1552248868576698368> 50K Food, **1x** <:wood:1552248876176637993> 50K Wood, **1x** <:stone:1552248885311832064> 50K Stone',
                    '',
                    '• **Recruit 12,000 Benders**\n└ **5x** <:CoinOfHarmony:1552960298674163825> Coin of Harmony, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **2x** <:cab:1552248868576698368> 50K Food, **2x** <:wood:1552248876176637993> 50K Wood, **2x** <:stone:1552248885311832064> 50K Stone',
                    '',
                    '• **Use any Scrolls 5 times**\n└ **1x** <:CoinOfHarmony:1552960298674163825> Coin of Harmony, **1x** <:XP:1552249667977478174> 5,000 EXP, **2x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **2x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **2x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                    '',
                    '• **Use any Scrolls 10 times**\n└ **3x** <:CoinOfHarmony:1552960298674163825> Coin of Harmony, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **5x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **5x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **5x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                    '',
                    '• **Use any Scrolls 15 times**\n└ **5x** <:CoinOfHarmony:1552960298674163825> Coin of Harmony, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:ConstructionAccelerator:1552242714815373353> 1h Construction Speedup, **1x** <:RecruitmentAccelerator:1552242719181639692> 1h Recruitment Speedup, **1x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup'
            ]
        },
        {
            'title': 'Day 2',
            'description': None,
            'lines': [
                    '• **Defeat Shattered Skulls 5 times**\n└ **1x** <:CoinOfHarmony:1552960298674163825> Coin of Harmony, **1x** <:XP:1552249667977478174> 5,000 EXP, **2x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **2x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **2x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                    '',
                    '• **Defeat Shattered Skulls 10 times**\n└ **3x** <:CoinOfHarmony:1552960298674163825> Coin of Harmony, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **5x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **5x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **5x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                    '',
                    '• **Defeat Shattered Skulls 15 times**\n└ **5x** <:CoinOfHarmony:1552960298674163825> Coin of Harmony, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:ConstructionAccelerator:1552242714815373353> 1h Construction Speedup, **1x** <:RecruitmentAccelerator:1552242719181639692> 1h Recruitment Speedup, **1x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup',
                    '',
                    '• **Send airship 1 time**\n└ **1x** <:CoinOfHarmony:1552960298674163825> Coin of Harmony, **1x** <:XP:1552249667977478174> 5,000 EXP, **1x** <:cab:1552248868576698368> 10K Food, **1x** <:wood:1552248876176637993> 10K Wood, **1x** <:stone:1552248885311832064> 10K Stone',
                    '',
                    '• **Send airship 3 times**\n└ **3x** <:CoinOfHarmony:1552960298674163825> Coin of Harmony, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **2x** <:cab:1552248868576698368> 10K Food, **2x** <:wood:1552248876176637993> 10K Wood, **2x** <:stone:1552248885311832064> 10K Stone',
                    '',
                    '• **Successfully raid other airships 2 times**\n└ **5x** <:CoinOfHarmony:1552960298674163825> Coin of Harmony, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:cab:1552248868576698368> 50K Food, **1x** <:wood:1552248876176637993> 50K Wood, **1x** <:stone:1552248885311832064> 50K Stone'
            ]
        },
        {
            'title': 'Day 3',
            'description': None,
            'lines': [
                    '• **Gather 100,000 Resources from the Field**\n└ **1x** <:CoinOfHarmony:1552960298674163825> Coin of Harmony, **1x** <:XP:1552249667977478174> 5,000 EXP, **2x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **2x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **2x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                    '',
                    '• **Gather 300,000 Resources from the Field**\n└ **3x** <:CoinOfHarmony:1552960298674163825> Coin of Harmony, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **5x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **5x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **5x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                    '',
                    '• **Gather 500,000 Resources from the Field**\n└ **5x** <:CoinOfHarmony:1552960298674163825> Coin of Harmony, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:ConstructionAccelerator:1552242714815373353> 1h Construction Speedup, **1x** <:RecruitmentAccelerator:1552242719181639692> 1h Recruitment Speedup, **1x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup',
                    '',
                    '• **Purchase items at the Trading Post 3 times**\n└ **1x** <:CoinOfHarmony:1552960298674163825> Coin of Harmony, **1x** <:XP:1552249667977478174> 5,000 EXP, **1x** <:cab:1552248868576698368> 10K Food, **1x** <:wood:1552248876176637993> 10K Wood, **1x** <:stone:1552248885311832064> 10K Stone',
                    '',
                    '• **Purchase items at the Trading Post 10 times**\n└ **3x** <:CoinOfHarmony:1552960298674163825> Coin of Harmony, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **2x** <:cab:1552248868576698368> 10K Food, **2x** <:wood:1552248876176637993> 10K Wood, **2x** <:stone:1552248885311832064> 10K Stone',
                    '',
                    '• **Purchase items at the Trading Post 15 times**\n└ **5x** <:CoinOfHarmony:1552960298674163825> Coin of Harmony, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:cab:1552248868576698368> 50K Food, **1x** <:wood:1552248876176637993> 50K Wood, **1x** <:stone:1552248885311832064> 50K Stone'
            ]
        },
        {
            'title': 'Day 4',
            'description': None,
            'lines': [
                    '• **Donate to alliance research 5 times**\n└ **1x** <:CoinOfHarmony:1552960298674163825> Coin of Harmony, **1x** <:XP:1552249667977478174> 5,000 EXP, **1x** <:cab:1552248868576698368> 10K Food, **1x** <:wood:1552248876176637993> 10K Wood, **1x** <:stone:1552248885311832064> 10K Stone',
                    '',
                    '• **Donate to alliance research 20 times**\n└ **3x** <:CoinOfHarmony:1552960298674163825> Coin of Harmony, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **2x** <:cab:1552248868576698368> 10K Food, **2x** <:wood:1552248876176637993> 10K Wood, **2x** <:stone:1552248885311832064> 10K Stone',
                    '',
                    '• **Donate to alliance research 40 times**\n└ **5x** <:CoinOfHarmony:1552960298674163825> Coin of Harmony, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:cab:1552248868576698368> 50K Food, **1x** <:wood:1552248876176637993> 50K Wood, **1x** <:stone:1552248885311832064> 50K Stone',
                    '',
                    '• **Destroy Shattered Skulls\' Fortress 1 time**\n└ **1x** <:CoinOfHarmony:1552960298674163825> Coin of Harmony, **1x** <:XP:1552249667977478174> 5,000 EXP, **2x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **2x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **2x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                    '',
                    '• **Destroy Shattered Skulls\' Fortress 3 times**\n└ **3x** <:CoinOfHarmony:1552960298674163825> Coin of Harmony, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **5x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **5x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **5x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                    '',
                    '• **Destroy Shattered Skulls\' Fortress 5 times**\n└ **5x** <:CoinOfHarmony:1552960298674163825> Coin of Harmony, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:ConstructionAccelerator:1552242714815373353> 1h Construction Speedup, **1x** <:RecruitmentAccelerator:1552242719181639692> 1h Recruitment Speedup, **1x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup'
            ]
        },
        {
            'title': 'Day 5',
            'description': None,
            'lines': [
                    '• **Increase Power by 10,000 (Excluding Hero Power)**\n└ **1x** <:CoinOfHarmony:1552960298674163825> Coin of Harmony, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **2x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **2x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **2x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                    '',
                    '• **Increase Power by 20,000 (Excluding Hero Power)**\n└ **2x** <:CoinOfHarmony:1552960298674163825> Coin of Harmony, **2x** <:SilverParchment:1552249257334145044> Silver Scroll, **5x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **5x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **5x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                    '',
                    '• **Increase Power by 30,000 (Excluding Hero Power)**\n└ **3x** <:CoinOfHarmony:1552960298674163825> Coin of Harmony, **3x** <:SilverParchment:1552249257334145044> Silver Scroll, **10x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **10x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **10x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                    '',
                    '• **Increase Power by 40,000 (Excluding Hero Power)**\n└ **5x** <:CoinOfHarmony:1552960298674163825> Coin of Harmony, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **15x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **15x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **15x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                    '',
                    '• **Increase Power by 60,000 (Excluding Hero Power)**\n└ **100x** <:gem:1552242012663586866> Gem, **7x** <:CoinOfHarmony:1552960298674163825> Coin of Harmony, **2x** <:GoldenParchment:1552241998931427349> Golden Scroll, **2x** <:ConstructionAccelerator:1552242714815373353> 1h Construction Speedup, **2x** <:RecruitmentAccelerator:1552242719181639692> 1h Recruitment Speedup, **2x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup',
                    '',
                    '• **Increase Power by 90,000 (Excluding Hero Power)**\n└ **200x** <:gem:1552242012663586866> Gem, **10x** <:CoinOfHarmony:1552960298674163825> Coin of Harmony, **3x** <:GoldenParchment:1552241998931427349> Golden Scroll, **3x** <:ConstructionAccelerator:1552242714815373353> 1h Construction Speedup, **3x** <:RecruitmentAccelerator:1552242719181639692> 1h Recruitment Speedup, **3x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup'
            ]
        }
        ],
        'rewards': []
    },
    'balance-and-order': {
        'id': 'balance-and-order',
        'name': 'Balance and Order',
        'description': 'You are the guardians of balance and order.',
        'duration': 3,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': "bno.png",
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [],
        'informations': [
            'This is a special event everyone gets upon unlocking the calendar (**Town Hall 4** and **Chapter 4**).'
        ],
        'details_lines': [
            'Gather resources on the field, recruit benders and defeat Shattered Skulls. Reach the goals and get rewards.'
        ],
        'tasks': [{
            'title': None,
            'description': None,
            'lines': [
                '• **Defeat 3 Shattered Skulls**\n└ **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **50,000x** <:cab:1552248868576698368> Food, **50,000x** <:wood:1552248876176637993> Wood, **50,000x** <:stone:1552248885311832064> Stone',
                '',
                '• **Recruit 2,000 Benders**\n└ **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **10,000x** <:cab:1552248868576698368> Food, **10,000x** <:wood:1552248876176637993> Wood, **10,000x** <:stone:1552248885311832064> Stone',
                '',
                '• **Recruit 6,000 Benders**\n└ **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **30,000x** <:cab:1552248868576698368> Food, **30,000x** <:wood:1552248876176637993> Wood, **30,000x** <:stone:1552248885311832064> Stone',
                '',
                '• **Defeat 10 Shattered Skulls**\n└ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **50,000x** <:cab:1552248868576698368> Food, **50,000x** <:wood:1552248876176637993> Wood, **50,000x** <:stone:1552248885311832064> Stone',
                '',
                '• **Gather 100,000 Resources from the Field**\n└ **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **1x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **1x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **1x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                '',
                '• **Gather 300,000 Resources from the Field**\n└ **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **3x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **3x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **3x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup'
            ]
        }],
        'rewards': []
    },
    'beyond-limits': {
        'id': 'beyond-limits',
        'name': 'Beyond Limits',
        'description': 'Keep trying and strive to surpass your limits!',
        'duration': 1,
        'repeat': 28,
        'start_date': None,
        'seed_start_date': None,
        'image': None,
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [],
        'informations': [
            'This event becomes available once you unlock the event calendar (**Town Hall 4** and **Chapter 4**).'
        ],
        'details_lines': [
            'Increase your power (excluding Hero Power) to earn rewards.'
        ],
        'tasks': [{
            'title': None,
            'description': None,
            'lines': [
                '• **Increase Power by 30,000 (Excluding Hero Power)**\n└ **100x** <:gem:1552242012663586866> Gem, **5x** <:Accelerator:1552248439260315729> 5m Speedup, **1x** <:cab:1552248868576698368> 150K Food, **1x** <:wood:1552248876176637993> 150K Wood, **1x** <:stone:1552248885311832064> 150K Stone',
                '',
                '• **Increase Power by 60,000 (Excluding Hero Power)**\n└ **150x** <:gem:1552242012663586866> Gem, **10x** <:Accelerator:1552248439260315729> 5m Speedup, **2x** <:cab:1552248868576698368> 150K Food, **2x** <:wood:1552248876176637993> 150K Wood, **2x** <:stone:1552248885311832064> 150K Stone',
                '',
                '• **Increase Power by 120,000 (Excluding Hero Power)**\n└ **200x** <:gem:1552242012663586866> Gem, **2x** <:Accelerator:1552248439260315729> 1h Speedup, **3x** <:cab:1552248868576698368> 150K Food, **3x** <:wood:1552248876176637993> 150K Wood, **3x** <:stone:1552248885311832064> 150K Stone',
                '',
                '• **Increase Power by 180,000 (Excluding Hero Power)**\n└ **250x** <:gem:1552242012663586866> Gem, **3x** <:Accelerator:1552248439260315729> 1h Speedup, **4x** <:cab:1552248868576698368> 150K Food, **4x** <:wood:1552248876176637993> 150K Wood, **4x** <:stone:1552248885311832064> 150K Stone',
                '',
                '• **Increase Power by 240,000 (Excluding Hero Power)**\n└ **300x** <:gem:1552242012663586866> Gem, **4x** <:Accelerator:1552248439260315729> 1h Speedup, **5x** <:cab:1552248868576698368> 150K Food, **5x** <:wood:1552248876176637993> 150K Wood, **5x** <:stone:1552248885311832064> 150K Stone',
                '',
                '• **Increase Power by 300,000 (Excluding Hero Power)**\n└ **500x** <:gem:1552242012663586866> Gem, **5x** <:Accelerator:1552248439260315729> 1h Speedup, **10x** <:cab:1552248868576698368> 150K Food, **10x** <:wood:1552248876176637993> 150K Wood, **10x** <:stone:1552248885311832064> 150K Stone'
            ]
        }],
        'rewards': []
    },
    'bortes-scheme': {
        'id': 'bortes-scheme',
        'name': "Borte's Scheme",
        'description': "Defeat Shattered Skulls to get Borte's Drum and Beads!",
        'duration': 2,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': "borte.png",
        'disclaimer': None,
        'tips': [],
        'guide': [
            "🥁 You can use Borte's Drums and Beads anytime! Focus on getting the items by defeating Shattered Skulls while the event is on.",
            '🥁 Save up AP potions when you see this event pop up in the calendar.',
            "└ If you need more AP potions they're available in the VIP shop and Trading Post, and can be obtained/raided from green airships."
        ],
        'informations': [
            "This event does not have any reward other than getting Borte's Drum and Beads."
        ],
        'details_lines': [
            "🥁 During the event period, defeating Shattered Skulls on the field might grant you Borte's Drum and Beads.",
            "🥁 Using Borte's Drum and Beads allows you to spawn a special enemy:",
            "└ Borte's Drum ➔ Borte's Berserker",
            "└ Borte's Beads ➔ Borte's Elite Berserker",
            "🥁 Defeating Berserkers will grant you Borte Spirit Shards that can be used to upgrade Borte."
        ],
        'tasks': [],
        'rewards': []
    },
    'build-strength': {
        'id': 'build-strength',
        'name': 'Build Strength',
        'description': 'Power Competition!',
        'duration': 2,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': "strength.png",
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [],
        'guide': [
            '💪 Start 2 builds ahead of time so they finish as soon as this event starts.',
            '└ Pay 100 gems to open the second construction queue if you don\'t have the construction bundle.',
            '└ Best upgrades: Town Hall, walls, healing centres, and refineries.',
            '💪 Start research ahead of time so it finishes as soon as this event starts.',
            '└ Best research: level 4/5 on 5-level research, level 8/9/10 on 10-level research, and bender tier upgrades.',
            '💪 Start training benders before the event begins so you can collect them as soon as it starts.',
            '└ Upgrading benders to a higher tier can be done in larger batches, which is more time and cost effective.',
            '💪 Always save your companion upgrades for a power-up event!'
        ],
        'informations': [
            'This event becomes available once you unlock the event calendar (**Town Hall 4** and **Chapter 4**).'
        ],
        'details_lines': [
            'Strengthen your power through building upgrades, research, and bender recruiting.'
        ],
        'tasks': [{
            'title': None,
            'description': None,
            'lines': [
                '• **Increase Power by 60,000 (Excluding Hero Power)**\n└ **3x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **5x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **5x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **5x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup, **5x** <:HealingAccelerator:1552248439260315729> 5m Healing Speedup',
                '',
                '• **Increase Power by 120,000 (Excluding Hero Power)**\n└ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **1x** <:ConstructionAccelerator:1552242714815373353> 1h Construction Speedup, **1x** <:RecruitmentAccelerator:1552242719181639692> 1h Recruitment Speedup, **1x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup, **1x** <:HealingAccelerator:1552248439260315729> 1h Healing Speedup',
                '',
                '• **Increase Power by 180,000 (Excluding Hero Power)**\n└ **2x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **2x** <:ConstructionAccelerator:1552242714815373353> 1h Construction Speedup, **2x** <:RecruitmentAccelerator:1552242719181639692> 1h Recruitment Speedup, **2x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup, **2x** <:HealingAccelerator:1552248439260315729> 1h Healing Speedup',
                '',
                '• **Increase Power by 240,000 (Excluding Hero Power)**\n└ **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **3x** <:ConstructionAccelerator:1552242714815373353> 1h Construction Speedup, **3x** <:RecruitmentAccelerator:1552242719181639692> 1h Recruitment Speedup, **3x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup, **3x** <:HealingAccelerator:1552248439260315729> 1h Healing Speedup',
                '',
                '• **Increase Power by 300,000 (Excluding Hero Power)**\n└ **3x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **5x** <:ConstructionAccelerator:1552242714815373353> 1h Construction Speedup, **5x** <:RecruitmentAccelerator:1552242719181639692> 1h Recruitment Speedup, **5x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup, **5x** <:HealingAccelerator:1552248439260315729> 1h Healing Speedup'
            ]
        }],
        'rewards': [{
            'title': 'Ranking Rewards',
            'description': None,
            'lines': [
                '• **1** ➔ **30x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **1,000x** <:gem:1552242012663586866> Gem, **20x** <:Accelerator:1552248439260315729> 1h Speedup, **10x** <:cab:1552248868576698368> 150K Food, **10x** <:wood:1552248876176637993> 150K Wood',
                '• **2** ➔ **20x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **500x** <:gem:1552242012663586866> Gem, **15x** <:Accelerator:1552248439260315729> 1h Speedup, **8x** <:cab:1552248868576698368> 150K Food, **8x** <:wood:1552248876176637993> 150K Wood',
                '• **3** ➔ **10x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **300x** <:gem:1552242012663586866> Gem, **10x** <:Accelerator:1552248439260315729> 1h Speedup, **6x** <:cab:1552248868576698368> 150K Food, **6x** <:wood:1552248876176637993> 150K Wood',
                '• **4-10** ➔ **5x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **200x** <:gem:1552242012663586866> Gem, **5x** <:Accelerator:1552248439260315729> 1h Speedup, **4x** <:cab:1552248868576698368> 150K Food, **4x** <:wood:1552248876176637993> 150K Wood',
                '• **11-20** ➔ **3x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **100x** <:gem:1552242012663586866> Gem, **3x** <:Accelerator:1552248439260315729> 1h Speedup, **3x** <:cab:1552248868576698368> 150K Food, **3x** <:wood:1552248876176637993> 150K Wood',
                '• **21-50** ➔ **2x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **50x** <:gem:1552242012663586866> Gem, **2x** <:Accelerator:1552248439260315729> 1h Speedup, **2x** <:cab:1552248868576698368> 150K Food, **2x** <:wood:1552248876176637993> 150K Wood',
                '• **51-100** ➔ **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **20x** <:gem:1552242012663586866> Gem, **1x** <:Accelerator:1552248439260315729> 1h Speedup, **1x** <:cab:1552248868576698368> 150K Food, **1x** <:wood:1552248876176637993> 150K Wood'
            ]
        }]
    },
    'the-dominator': {
        'id': 'the-dominator',
        'name': 'The Dominator',
        'description': 'Build a frontline in the Rift to bring peace to the raging spirits. Alliance members assemble!',
        'duration': 3,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': None,
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [],
        'informations': [],
        'details_lines': [
            'Raging spirits are crossing over through the Rift. You must strengthen yourself and collaborate with your alliance to stop them.'
        ],
        'tasks': [{
            'title': 'Task Line',
            'description': None,
            'lines': [
                '• **Participate in Invasion 1 time**\n└ **100x** <:gem:1552242012663586866> Gem, **2,000x** <:forgecoin:1552248860754313266> Forge Coin, **2x** <:PurifiedEssence:1552248318329884732> Purified Essence, **200x** <:VerdantSplinter:1552248305029742604> Verdant Splinter',
                '• **Participate in Invasion 3 times**\n└ **200x** <:gem:1552242012663586866> Gem, **3,000x** <:forgecoin:1552248860754313266> Forge Coin, **5x** <:PurifiedEssence:1552248318329884732> Purified Essence, **500x** <:VerdantSplinter:1552248305029742604> Verdant Splinter',
                '• **Participate in Invasion 5 times**\n└ **300x** <:gem:1552242012663586866> Gem, **5,000x** <:forgecoin:1552248860754313266> Forge Coin, **10x** <:PurifiedEssence:1552248318329884732> Purified Essence, **1,000x** <:VerdantSplinter:1552248305029742604> Verdant Splinter'
            ]
        }],
        'rewards': []
    },
    'gem-rush': {
        'id': 'gem-rush',
        'name': 'Gem Rush',
        'description': "Everyone's friend, Gems!",
        'duration': 2,
        'repeat': 28,
        'start_date': None,
        'seed_start_date': None,
        'image': "gem.png",
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [],
        'guide': [
            '💎 This is objectively the worst event because it does not line up with Wheel of Fate on late game servers (the only event where spending a bunch of Gems is worthwhile), so don\'t bother completing it.'
        ],
        'informations': [],
        'details_lines': [
            'Enjoy great benefits by using gems for a limited time!'
        ],
        'tasks': [{
            'title': 'Gem Milestones',
            'description': None,
            'lines': [
                '• **Use 200 Gems**\n└ **1x** <:Accelerator:1552248439260315729> 1h Speedup, **2x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **2x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge',
                '',
                '• **Use 500 Gems**\n└ **3x** <:Accelerator:1552248439260315729> 1h Speedup, **5x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge',
                '',
                '• **Use 1,500 Gems**\n└ **4x** <:Accelerator:1552248439260315729> 1h Speedup, **10x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **10x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge',
                '',
                '• **Use 4,000 Gems**\n└ **6x** <:Accelerator:1552248439260315729> 1h Speedup, **4x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **2x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge',
                '',
                '• **Use 8,000 Gems**\n└ **10x** <:Accelerator:1552248439260315729> 1h Speedup, **6x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **3x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge',
                '',
                '• **Use 12,000 Gems**\n└ **15x** <:Accelerator:1552248439260315729> 1h Speedup, **10x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **5x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge',
                '',
                '• **Use 18,000 Gems**\n└ **1x** <:Accelerator:1552248439260315729> 1d Speedup, **15x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **10x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge',
                '',
                '• **Use 25,000 Gems**\n└ **2x** <:Accelerator:1552248439260315729> 1d Speedup, **20x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **15x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge'
            ]
        }],
        'rewards': []
    },
    'glorious-victory': {
        'id': 'glorious-victory',
        'name': 'Glorious Victory',
        'description': 'The joy of victory is doubled when shared.',
        'duration': 2,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': "gv.png",
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [],
        'guide': [
            '🏅 Organise set times with your alliance members to run rallies against higher-level fortresses.',
            '└ You can also hit fortresses solo, but they give more points the more people join the rally!',
            '🏅 Save up your AP potions when you see this event show up in the calendar.',
            '└ Need more? AP potions are available in the VIP shop and can be obtained or raided from green airships.'
        ],
        'informations': [],
        'details_lines': [
            'Destroy Shattered Skulls\' Fortresses on the field and earn points.',
            'Shattered Skulls\' Fortresses are very powerful. Cooperate with alliance members to destroy them.',
            'Fortresses provide different points depending on their level.',
            'Alliances that rank in the event and score at least 200 points will receive amazing rewards.',
            '',
            '**Scoring Rules**',
            'Level 1: 10 Points',
            'Level 2: 20 Points',
            'Level 3: 30 Points',
            'Level 4: 45 Points',
            'Level 5: 50 Points',
            'Level 6: 60 Points',
            'Level 7: 70 Points',
            'Level 8: 80 Points'
        ],
        'tasks': [{
            'title': 'Victory Tasks',
            'description': None,
            'lines': [
                '• **Secure 30 points**\n└ **100x** <:gem:1552242012663586866> Gem, **3x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **3x** <:RareSpiritBadge:1552240841471295589> Rare Spirit Badge, **1x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup',
                '',
                '• **Secure 70 points**\n└ **150x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **3x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup',
                '',
                '• **Secure 120 points**\n└ **200x** <:gem:1552242012663586866> Gem, **3x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **3x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **5x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup',
                '',
                '• **Secure 120 points**\n└ **300x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **10x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup'
            ]
        }],
        'rewards': [{
            'title': 'Alliance Leaderboard Rewards',
            'description': None,
            'lines': [
                '• **1** ➔ **20x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:EpicDecoCustomChest:1552905567788474378> Epic Deco Custom Chest, **20x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **10x** <:Accelerator:1552248439260315729> 1h Speedup, **20x** <:XP:1552249667977478174> 5,000 EXP',
                '• **2** ➔ **15x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:EpicDecoCustomChest:1552905567788474378> Epic Deco Custom Chest, **15x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **5x** <:Accelerator:1552248439260315729> 1h Speedup, **15x** <:XP:1552249667977478174> 5,000 EXP',
                '• **3** ➔ **10x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:EpicDecoCustomChest:1552905567788474378> Epic Deco Custom Chest, **10x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **3x** <:Accelerator:1552248439260315729> 1h Speedup, **10x** <:XP:1552249667977478174> 5,000 EXP',
                '• **4-5** ➔ **5x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **2x** <:Accelerator:1552248439260315729> 1h Speedup, **5x** <:XP:1552249667977478174> 5,000 EXP',
                '• **6-10** ➔ **2x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **2x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **1x** <:Accelerator:1552248439260315729> 1h Speedup, **2x** <:XP:1552249667977478174> 5,000 EXP'
            ]
        }]
    },
    'harvest-season': {
        'id': 'harvest-season',
        'name': 'Harvest Season',
        'description': 'The seasons have turned, and harvest season is upon us.',
        'duration': 2,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': "harvest.png",
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [],
        'informations': [],
        'details_lines': [
            'Gather resources from the field and purchase items at the Trading Post to earn rewards.'
        ],
        'tasks': [{
            'title': 'Harvest Tasks',
            'description': None,
            'lines': [
                '• **Gather 200,000 Resources from the Field**\n└ **1x** <:XP:1552249667977478174> 5,000 EXP, **1x** <:cab:1552248868576698368> 10K Food, **1x** <:wood:1552248876176637993> 10K Wood, **1x** <:stone:1552248885311832064> 10K Stone',
                '',
                '• **Gather 500,000 Resources from the Field**\n└ **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **3x** <:cab:1552248868576698368> 10K Food, **3x** <:wood:1552248876176637993> 10K Wood, **3x** <:stone:1552248885311832064> 10K Stone',
                '',
                '• **Gather 1,000,000 Resources from the Field**\n└ **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:cab:1552248868576698368> 50K Food, **1x** <:wood:1552248876176637993> 50K Wood, **1x** <:stone:1552248885311832064> 50K Stone',
                '',
                '• **Purchase items at the Trading Post 5 times**\n└ **1x** <:XP:1552249667977478174> 5,000 EXP, **5x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup, **1x** <:potion:1552249662960836678> AP Potion 100, **1x** <:SealOfSolidarity:1552955321084018770> Seal of Solidarity',
                '',
                '• **Purchase items at the Trading Post 15 times**\n└ **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **1x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup, **3x** <:potion:1552249662960836678> AP Potion 100, **2x** <:SealOfSolidarity:1552955321084018770> Seal of Solidarity',
                '',
                '• **Purchase items at the Trading Post 30 times**\n└ **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **2x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup, **5x** <:potion:1552249662960836678> AP Potion 100, **3x** <:SealOfSolidarity:1552955321084018770> Seal of Solidarity'
            ]
        }],
        'rewards': []
    },
    'journey-of-us': {
        'id': 'journey-of-us',
        'name': 'Journey of Us',
        'description': "Let's not forget our journey.",
        'duration': 2,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': 'journey.png',
        'disclaimer': None,
        'tips': [],
        'informations': [],
        'details_lines': [
            'Every step has been meaningful. Use scrolls and send or raid airships to earn rewards.'
        ],
        'tasks': [{
            'title': 'Journey Tasks',
            'description': None,
            'lines': [
                '• **Use Silver Scroll 5 times**\n└ **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **1x** <:XP:1552249667977478174> 1,000 EXP, **1x** <:cab:1552248868576698368> 10K Food, **1x** <:wood:1552248876176637993> 10K Wood, **1x** <:stone:1552248885311832064> 10K Stone',
                '',
                '• **Use Silver Scroll 20 times**\n└ **3x** <:SilverParchment:1552249257334145044> Silver Scroll, **1x** <:XP:1552249667977478174> 5,000 EXP, **3x** <:cab:1552248868576698368> 10K Food, **3x** <:wood:1552248876176637993> 10K Wood, **3x** <:stone:1552248885311832064> 10K Stone',
                '',
                '• **Use Golden Scroll 5 times**\n└ **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:XP:1552249667977478174> 1,000 EXP, **1x** <:cab:1552248868576698368> 10K Food, **1x** <:wood:1552248876176637993> 10K Wood, **1x** <:stone:1552248885311832064> 10K Stone',
                '',
                '• **Use Golden Scroll 20 times**\n└ **3x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:XP:1552249667977478174> 1,000 EXP, **3x** <:cab:1552248868576698368> 10K Food, **3x** <:wood:1552248876176637993> 10K Wood, **3x** <:stone:1552248885311832064> 10K Stone',
                '',
                '• **Send airship 4 times**\n└ **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **2x** <:XP:1552249667977478174> 1,000 EXP, **5x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **5x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **5x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                '',
                '• **Successfully raid other airships 4 times**\n└ **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:XP:1552249667977478174> 5,000 EXP, **1x** <:ConstructionAccelerator:1552242714815373353> 1h Construction Speedup, **1x** <:RecruitmentAccelerator:1552242719181639692> 1h Recruitment Speedup, **1x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup'
            ]
        }],
        'rewards': []
    },
    'login': {
        'id': 'login',
        'name': '7-Day Login Event',
        'description': "Log in and get Legendary Airbender hero 'Bumi'!",
        'duration': 'Always',
        'repeat': 0,
        'start_date': None,
        'seed_start_date': None,
        'image': None,
        'disclaimer': None,
        'tips': [],
        'informations': [
            'Welcome to Avatar Legends: Realms Collide!',
            'Log in every day for 7 days to get amazing rewards!',
            'This event lasts for 30 days!'
        ],
        'details_lines': [
            "Log in and get Legendary Airbender hero 'Bumi'!"
        ],
        'tasks': [{
            'title': 'Daily Login',
            'description': None,
            'lines': [
                '• **Log in for 1 Day**\n└ **100x** <:gem:1552242012663586866> Gem',
                '• **Log in for 2 Days**\n└ **10x** <:SpiritFragment:1552242006871376002> Bumi Spirit Shard',
                '• **Log in for 3 Days**\n└ **5x** <:GoldenParchment:1552241998931427349> Golden Scroll',
                '• **Log in for 4 Days**\n└ **144x** <:Accelerator:1552248439260315729> 5m Speedup',
                '• **Log in for 5 Days**\n└ **50x** <:XP:1552249667977478174> Book of Experience (1,000 Exp)',
                '• **Log in for 6 Days**\n└ **10x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard',
                '• **Log in for 7 Days**\n└ **20x** <:SpiritFragment:1552242006871376002> Bumi Spirit Shard'
            ]
        }],
        'rewards': []
    },
    'melt-the-candle': {
        'id': 'melt-the-candle',
        'name': 'Melt the Candle',
        'description': 'Burn through speedups to melt the candle and reap rewards!',
        'duration': 2,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': "candle.png",
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [],
        'guide': [
            '🔥 This event is expensive, only participate in this event if you are gonna use speedups anyway or you are P2P!',
            '└ Max task at 12000 minutes = 200 hours = ~8 days',
        ],
        'informations': [],
        'details_lines': [
            'Use speedups to melt the candle and unlock milestone rewards.'
        ],
        'tasks': [{
            'title': 'Task Milestones',
            'description': None,
            'lines': [
                '• **Use 200 Speedup**\n└ **3x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **5x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **5x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **5x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup, **5x** <:HealingAccelerator:1552248439260315729> 5m Healing Speedup',
                '',
                '• **Use 1,000 Speedup**\n└ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **1x** <:ConstructionAccelerator:1552242714815373353> 1h Construction Speedup, **1x** <:RecruitmentAccelerator:1552242719181639692> 1h Recruitment Speedup, **1x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup, **1x** <:HealingAccelerator:1552248439260315729> 1h Healing Speedup',
                '',
                '• **Use 3,000 Speedup**\n└ **2x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **2x** <:ConstructionAccelerator:1552242714815373353> 1h Construction Speedup, **2x** <:RecruitmentAccelerator:1552242719181639692> 1h Recruitment Speedup, **2x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup, **2x** <:HealingAccelerator:1552248439260315729> 1h Healing Speedup',
                '',
                '• **Use 6,000 Speedup**\n└ **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **3x** <:ConstructionAccelerator:1552242714815373353> 1h Construction Speedup, **3x** <:RecruitmentAccelerator:1552242719181639692> 1h Recruitment Speedup, **3x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup, **3x** <:HealingAccelerator:1552248439260315729> 1h Healing Speedup',
                '',
                '• **Use 12,000 Speedup**\n└ **3x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **5x** <:ConstructionAccelerator:1552242714815373353> 1h Construction Speedup, **5x** <:RecruitmentAccelerator:1552242719181639692> 1h Recruitment Speedup, **5x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup, **5x** <:HealingAccelerator:1552248439260315729> 1h Healing Speedup'
            ]
        }],
        'rewards': [{
            'title': 'Ranking Rewards',
            'description': None,
            'lines': [
                '• **1** ➔ **30x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **1,000x** <:gem:1552242012663586866> Gem, **20x** <:Accelerator:1552248439260315729> 1h Speedup, **10x** <:cab:1552248868576698368> 150K Food, **10x** <:wood:1552248876176637993> 150K Wood',
                '• **2** ➔ **20x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **500x** <:gem:1552242012663586866> Gem, **15x** <:Accelerator:1552248439260315729> 1h Speedup, **8x** <:cab:1552248868576698368> 150K Food, **8x** <:wood:1552248876176637993> 150K Wood',
                '• **3** ➔ **10x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **300x** <:gem:1552242012663586866> Gem, **10x** <:Accelerator:1552248439260315729> 1h Speedup, **6x** <:cab:1552248868576698368> 150K Food, **6x** <:wood:1552248876176637993> 150K Wood',
                '• **4-10** ➔ **5x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **200x** <:gem:1552242012663586866> Gem, **5x** <:Accelerator:1552248439260315729> 1h Speedup, **4x** <:cab:1552248868576698368> 150K Food, **4x** <:wood:1552248876176637993> 150K Wood',
                '• **11-20** ➔ **3x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **100x** <:gem:1552242012663586866> Gem, **3x** <:Accelerator:1552248439260315729> 1h Speedup, **3x** <:cab:1552248868576698368> 150K Food, **3x** <:wood:1552248876176637993> 150K Wood',
                '• **21-50** ➔ **2x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **50x** <:gem:1552242012663586866> Gem, **2x** <:Accelerator:1552248439260315729> 1h Speedup, **2x** <:cab:1552248868576698368> 150K Food, **2x** <:wood:1552248876176637993> 150K Wood',
                '• **51-100** ➔ **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **20x** <:gem:1552242012663586866> Gem, **1x** <:Accelerator:1552248439260315729> 1h Speedup, **1x** <:cab:1552248868576698368> 150K Food, **1x** <:wood:1552248876176637993> 150K Wood'
            ]
        }]
    },
    'readiness': {
        'id': 'readiness',
        'name': 'Readiness',
        'description': 'Use scrolls and gather resources from the field to earn rewards!',
        'duration': 2,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': "readiness.png",
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [],
        'informations': [],
        'details_lines': [
            'Use Silver and Golden Scrolls and gather resources to prove your readiness.'
        ],
        'tasks': [{
            'title': 'Readiness Tasks',
            'description': None,
            'lines': [
                '• **Use 5 Silver Scrolls**\n└ **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **1x** <:XP:1552249667977478174> 1,000 EXP, **5x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **5x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **5x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                '',
                '• **Use 15 Silver Scrolls**\n└ **3x** <:SilverParchment:1552249257334145044> Silver Scroll, **1x** <:XP:1552249667977478174> 5,000 EXP, **1x** <:ConstructionAccelerator:1552242714815373353> 1h Construction Speedup, **1x** <:RecruitmentAccelerator:1552242719181639692> 1h Recruitment Speedup, **1x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup',
                '',
                '• **Use 5 Golden Scrolls**\n└ **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:XP:1552249667977478174> 1,000 EXP, **5x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **5x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **5x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                '',
                '• **Use 15 Golden Scrolls**\n└ **3x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:XP:1552249667977478174> 1,000 EXP, **1x** <:ConstructionAccelerator:1552242714815373353> 1h Construction Speedup, **1x** <:RecruitmentAccelerator:1552242719181639692> 1h Recruitment Speedup, **1x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup',
                '',
                '• **Gather 200,000 Resources from the Field**\n└ **1x** <:XP:1552249667977478174> 5,000 EXP, **1x** <:potion:1552249662960836678> AP Potion 100, **5x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup, **5x** <:HealingAccelerator:1552248439260315729> 5m Healing Speedup',
                '',
                '• **Gather 500,000 Resources from the Field**\n└ **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **2x** <:potion:1552249662960836678> AP Potion 100, **1x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup, **5x** <:HealingAccelerator:1552248439260315729> 5m Healing Speedup',
                '',
                '• **Gather 1,000,000 Resources from the Field**\n└ **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **5x** <:potion:1552249662960836678> AP Potion 100, **2x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup, **5x** <:HealingAccelerator:1552248439260315729> 5m Healing Speedup, **1x** <:DEFBoost:1552903152842440754> 8h Def Boost'
            ]
        }],
        'rewards': []
    },
    'roar-of-battle': {
        'id': 'roar-of-battle',
        'name': 'Roar of Battle',
        'description': 'Defeat Shattered Skulls to earn points!',
        'duration': 2,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': "rob.png",
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [],
        'guide': [
            '🐯 Whales don\'t tend to participate in this event, with a little dedication you can get on the leaderboard.',
            '🐯 **META STRATEGY:** Use multiple troops to fight Lv. 30 Shattered Skulls, you get points for every troop involved in the fight (as long as they win).',
            '🐯 Save up AP potions if you want to compete in the event.',
            '└ If you need more AP potions they\'re available in the VIP shop and Trading Post, and can be obtained/raided from green airships.'
        ],
        'informations': [],
        'details_lines': [
            '1. Defeat Shattered Skulls to earn points, **800** points for max event rewards.',
            '2. Keep earning points to compete for leaderboard rewards.',
            '3. Shattered Skulls provide different scores based on their level:',
            '└ Levels 1-6: 10 points',
            '└ Levels 7-9: 20 points',
            '└ Levels 10-12: 30 points',
            '└ Levels 13-15: 40 points',
            '└ Levels 16-17: 50 points',
            '└ Levels 18-19: 60 points',
            '└ Levels 20-22: 70 points',
            '└ Levels 23-24: 80 points',
            '└ Levels 25-26: 90 points',
            '└ Levels 27-28: 100 points',
            '└ Level 29: 110 points',
            '└ Level 30: 120 points',
            '└ Levels 31-35: 130 points',
            '└ Levels 36-40: 140 points'
        ],
        'tasks': [{
            'title': 'Combat Milestones',
            'description': None,
            'lines': [
                '• **Secure 200 points**\n└ **30x** <:gem:1552242012663586866> Gem, **2x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **2x** <:RareSpiritBadge:1552240841471295589> Rare Spirit Badge, **1x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup',
                '',
                '• **Secure 400 points**\n└ **60x** <:gem:1552242012663586866> Gem, **4x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **4x** <:RareSpiritBadge:1552240841471295589> Rare Spirit Badge, **2x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup',
                '',
                '• **Secure 600 points**\n└ **90x** <:gem:1552242012663586866> Gem, **2x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **2x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **3x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup',
                '',
                '• **Secure 800 points**\n└ **120x** <:gem:1552242012663586866> Gem, **4x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **4x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **5x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup'
            ]
        }],
        'rewards': [{
            'title': 'Leaderboard Rewards',
            'description': None,
            'lines': [
                '• **1** ➔ **500x** <:gem:1552242012663586866> Gem, **10x** <:GoldenParchment:1552241998931427349> Golden Scroll, **10x** <:Accelerator:1552248439260315729> 1h Speedup, **10x** <:cab:1552248868576698368> 50K Food, **10x** <:wood:1552248876176637993> 50K Wood',
                '• **2** ➔ **400x** <:gem:1552242012663586866> Gem, **8x** <:GoldenParchment:1552241998931427349> Golden Scroll, **8x** <:Accelerator:1552248439260315729> 1h Speedup, **8x** <:cab:1552248868576698368> 50K Food, **8x** <:wood:1552248876176637993> 50K Wood',
                '• **3** ➔ **300x** <:gem:1552242012663586866> Gem, **6x** <:GoldenParchment:1552241998931427349> Golden Scroll, **6x** <:Accelerator:1552248439260315729> 1h Speedup, **6x** <:cab:1552248868576698368> 50K Food, **6x** <:wood:1552248876176637993> 50K Wood',
                '• **4-10** ➔ **200x** <:gem:1552242012663586866> Gem, **4x** <:GoldenParchment:1552241998931427349> Golden Scroll, **4x** <:Accelerator:1552248439260315729> 1h Speedup, **4x** <:cab:1552248868576698368> 50K Food, **4x** <:wood:1552248876176637993> 50K Wood',
                '• **11-20** ➔ **100x** <:gem:1552242012663586866> Gem, **3x** <:GoldenParchment:1552241998931427349> Golden Scroll, **3x** <:Accelerator:1552248439260315729> 1h Speedup, **3x** <:cab:1552248868576698368> 50K Food, **3x** <:wood:1552248876176637993> 50K Wood',
                '• **21-50** ➔ **50x** <:gem:1552242012663586866> Gem, **2x** <:GoldenParchment:1552241998931427349> Golden Scroll, **2x** <:Accelerator:1552248439260315729> 1h Speedup, **2x** <:cab:1552248868576698368> 50K Food, **2x** <:wood:1552248876176637993> 50K Wood',
                '• **51-100** ➔ **20x** <:gem:1552242012663586866> Gem, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:Accelerator:1552248439260315729> 1h Speedup, **1x** <:cab:1552248868576698368> 50K Food, **1x** <:wood:1552248876176637993> 50K Wood'
            ]
        }]
    },
    'search-and-upgrade': {
        'id': 'search-and-upgrade',
        'name': 'Search and Upgrade',
        'description': "To achieve faster growth, it's important to observe your surroundings carefully!",
        'duration': 2,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': "search.png",
        'disclaimer': None,
        'tips': [],
        'informations': [],
        'details_lines': [
            'Increase your power through construction and complete Expedition missions to earn rewards.'
        ],
        'tasks': [{
            'title': 'Search & Upgrade Tasks',
            'description': None,
            'lines': [
                '• **Increase Power by 40,000 with Construction**\n└ **1x** <:XP:1552249667977478174> 5,000 EXP, **5x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup, **1x** <:cab:1552248868576698368> 50K Food, **1x** <:wood:1552248876176637993> 50K Wood, **1x** <:stone:1552248885311832064> 50K Stone',
                '',
                '• **Increase Power by 80,000 with Construction**\n└ **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **1x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup, **2x** <:cab:1552248868576698368> 50K Food, **2x** <:wood:1552248876176637993> 50K Wood, **2x** <:stone:1552248885311832064> 50K Stone',
                '',
                '• **Increase Power by 120,000 with Construction**\n└ **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **2x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup, **3x** <:cab:1552248868576698368> 50K Food, **3x** <:wood:1552248876176637993> 50K Wood, **3x** <:stone:1552248885311832064> 50K Stone',
                '',
                '• **Complete Expedition missions 5 times**\n└ **1x** <:XP:1552249667977478174> 5,000 EXP, **5x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **5x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **5x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                '',
                '• **Complete Expedition missions 10 times**\n└ **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **10x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **10x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **10x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                '',
                '• **Complete Expedition missions 20 times**\n└ **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **15x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **15x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **15x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup, **1x** <:SquadExpansion:1552956856241225729> 4h Squad Expansion'
            ]
        }],
        'rewards': []
    },
    'stay-focused': {
        'id': 'stay-focused',
        'name': 'Stay Focused',
        'description': 'Maintain your focus!',
        'duration': 2,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': "focus.png",
        'disclaimer': None,
        'tips': [],
        'informations': [],
        'details_lines': [
            'Gather resources from the field and complete Expedition missions to earn rewards.'
        ],
        'tasks': [{
            'title': 'Focus Tasks',
            'description': None,
            'lines': [
                '• **Gather 200,000 Resources from the Field**\n└ **1x** <:XP:1552249667977478174> 5,000 EXP, **5x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **5x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **5x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                '',
                '• **Gather 500,000 Resources from the Field**\n└ **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **10x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **10x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **10x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                '',
                '• **Gather 1,000,000 Resources from the Field**\n└ **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **15x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **15x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **15x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup, **1x** <:RandomTeleportation:1552957727125405766> Random City Relocation',
                '',
                '• **Complete Expedition missions 5 times**\n└ **1x** <:XP:1552249667977478174> 5,000 EXP, **1x** <:cab:1552248868576698368> 10K Food, **1x** <:wood:1552248876176637993> 10K Wood, **1x** <:stone:1552248885311832064> 10K Stone',
                '',
                '• **Complete Expedition missions 10 times**\n└ **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **3x** <:cab:1552248868576698368> 10K Food, **3x** <:wood:1552248876176637993> 10K Wood, **3x** <:stone:1552248885311832064> 10K Stone',
                '',
                '• **Complete Expedition missions 20 times**\n└ **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:cab:1552248868576698368> 50K Food, **1x** <:wood:1552248876176637993> 50K Wood, **1x** <:stone:1552248885311832064> 50K Stone, **1x** <:ATKBoost:1552903188351418429> 8h ATK Boost'
            ]
        }],
        'rewards': []
    },
    'supply-quest': {
        'id': 'supply-quest',
        'name': 'Supply Quest',
        'description': 'Gather resources and defeat Shattered Skulls to obtain Supply Chests!',
        'duration': 2,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': "supply.png",
        'disclaimer': None,
        'tips': [],
        'guide': [
            '📦 Use gathering boosts.',
            '📦 You can attack Shattered Skulls with multiple troops for more points and save your time. Note this will take a massive amount of AP.',
            '└ Need more? AP potions are available in the VIP shop and Trading Post, and can be obtained or raided from green airships.'
        ],
        'informations': [],
        'details_lines': [
            '1. Gather resources and defeat Shattered Skulls to obtain <:RewardChest:1552248338642894898> **Supply Chests**.',
            '2. Earn points to compete for a position on the leaderboard.',
            '└ **10** points per Shattered Skull.',
            '└ **1** point per **50K** resources.'
        ],
        'tasks': [],
        'rewards': [{
            'title': 'Leaderboard Rewards',
            'description': None,
            'lines': [
                '• **1** ➔ **500x** <:gem:1552242012663586866> Gem, **10x** <:GoldenParchment:1552241998931427349> Golden Scroll, **10x** <:Accelerator:1552248439260315729> 1h Speedup, **10x** <:cab:1552248868576698368> 50K Food, **10x** <:wood:1552248876176637993> 50K Wood',
                '• **2** ➔ **400x** <:gem:1552242012663586866> Gem, **8x** <:GoldenParchment:1552241998931427349> Golden Scroll, **8x** <:Accelerator:1552248439260315729> 1h Speedup, **8x** <:cab:1552248868576698368> 50K Food, **8x** <:wood:1552248876176637993> 50K Wood',
                '• **3** ➔ **300x** <:gem:1552242012663586866> Gem, **6x** <:GoldenParchment:1552241998931427349> Golden Scroll, **6x** <:Accelerator:1552248439260315729> 1h Speedup, **6x** <:cab:1552248868576698368> 50K Food, **6x** <:wood:1552248876176637993> 50K Wood',
                '• **4-10** ➔ **200x** <:gem:1552242012663586866> Gem, **4x** <:GoldenParchment:1552241998931427349> Golden Scroll, **4x** <:Accelerator:1552248439260315729> 1h Speedup, **4x** <:cab:1552248868576698368> 50K Food, **4x** <:wood:1552248876176637993> 50K Wood',
                '• **11-20** ➔ **100x** <:gem:1552242012663586866> Gem, **3x** <:GoldenParchment:1552241998931427349> Golden Scroll, **3x** <:Accelerator:1552248439260315729> 1h Speedup, **3x** <:cab:1552248868576698368> 50K Food, **3x** <:wood:1552248876176637993> 50K Wood',
                '• **21-50** ➔ **50x** <:gem:1552242012663586866> Gem, **2x** <:GoldenParchment:1552241998931427349> Golden Scroll, **2x** <:Accelerator:1552248439260315729> 1h Speedup, **2x** <:cab:1552248868576698368> 50K Food, **2x** <:wood:1552248876176637993> 50K Wood',
                '• **51-100** ➔ **20x** <:gem:1552242012663586866> Gem, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:Accelerator:1552248439260315729> 1h Speedup, **1x** <:cab:1552248868576698368> 50K Food, **1x** <:wood:1552248876176637993> 50K Wood'
            ]
        }]
    },
    'timeless': {
        'id': 'timeless',
        'name': 'Timeless',
        'description': 'Cherished values transcend the ages.',
        'duration': 1,
        'repeat': 28,
        'start_date': None,
        'seed_start_date': None,
        'image': "timeless.png",
        'disclaimer': None,
        'tips': [],
        'informations': [],
        'details_lines': [
            'Use speedup items to earn rewards.'
        ],
        'tasks': [{
            'title': 'Timeless Tasks',
            'description': None,
            'lines': [
                '• **Use Speedup items worth 200 minutes**\n└ **100x** <:gem:1552242012663586866> Gem, **5x** <:Accelerator:1552248439260315729> 5m Speedup, **1x** <:cab:1552248868576698368> 150K Food, **1x** <:wood:1552248876176637993> 150K Wood, **1x** <:stone:1552248885311832064> 150K Stone',
                '',
                '• **Use Speedup items worth 1,000 minutes**\n└ **150x** <:gem:1552242012663586866> Gem, **10x** <:Accelerator:1552248439260315729> 5m Speedup, **2x** <:cab:1552248868576698368> 150K Food, **2x** <:wood:1552248876176637993> 150K Wood, **2x** <:stone:1552248885311832064> 150K Stone',
                '',
                '• **Use Speedup items worth 3,000 minutes**\n└ **200x** <:gem:1552242012663586866> Gem, **2x** <:Accelerator:1552248439260315729> 1h Speedup, **3x** <:cab:1552248868576698368> 150K Food, **3x** <:wood:1552248876176637993> 150K Wood, **3x** <:stone:1552248885311832064> 150K Stone',
                '',
                '• **Use Speedup items worth 6,000 minutes**\n└ **250x** <:gem:1552242012663586866> Gem, **3x** <:Accelerator:1552248439260315729> 1h Speedup, **4x** <:cab:1552248868576698368> 150K Food, **4x** <:wood:1552248876176637993> 150K Wood, **4x** <:stone:1552248885311832064> 150K Stone',
                '',
                '• **Use Speedup items worth 12,000 minutes**\n└ **400x** <:gem:1552242012663586866> Gem, **5x** <:Accelerator:1552248439260315729> 1h Speedup, **5x** <:cab:1552248868576698368> 150K Food, **5x** <:wood:1552248876176637993> 150K Wood, **5x** <:stone:1552248885311832064> 150K Stone'
            ]
        }],
        'rewards': []
    },
    'unbreakable-will': {
        'id': 'unbreakable-will',
        'name': 'Unbreakable Will',
        'description': 'What matters is an unyielding determination!',
        'duration': 3,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': "will.png",
        'disclaimer': None,
        'tips': [],
        'informations': [],
        'details_lines': [
            'Use AP, gather resources in the city, and recruit benders to earn rewards.'
        ],
        'tasks': [{
            'title': 'Will Tasks',
            'description': None,
            'lines': [
                '• **Use 300 AP**\n└ **1x** <:ConstructionAccelerator:1552242714815373353> 1h Construction Speedup, **1x** <:cab:1552248868576698368> 10K Food, **1x** <:wood:1552248876176637993> 10K Wood, **1x** <:stone:1552248885311832064> 10K Stone',
                '',
                '• **Use 1,000 AP**\n└ **5x** <:ResearchAccelerator:1552242731085201408> 1h Research Speedup, **3x** <:cab:1552248868576698368> 10K Food, **3x** <:wood:1552248876176637993> 10K Wood, **3x** <:stone:1552248885311832064> 10K Stone',
                '',
                '• **Gather 20,000 Resources in the City**\n└ **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **1x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **1x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **1x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                '',
                '• **Gather 100,000 Resources in the City**\n└ **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **3x** <:ConstructionAccelerator:1552242714815373353> 5m Construction Speedup, **3x** <:RecruitmentAccelerator:1552242719181639692> 5m Recruitment Speedup, **3x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup',
                '',
                '• **Recruit 1,000 Benders**\n└ **1x** <:XP:1552249667977478174> 5,000 EXP, **1x** <:cab:1552248868576698368> 10K Food, **1x** <:wood:1552248876176637993> 10K Wood, **1x** <:stone:1552248885311832064> 10K Stone',
                '',
                '• **Recruit 2,000 Benders**\n└ **1x** <:RareSpiritBadge:1552240841471295589> Rare Spirit Badge, **3x** <:cab:1552248868576698368> 10K Food, **3x** <:wood:1552248876176637993> 10K Wood, **3x** <:stone:1552248885311832064> 10K Stone',
                '',
                '• **Recruit 6,000 Benders**\n└ **1x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **1x** <:cab:1552248868576698368> 50K Food, **1x** <:wood:1552248876176637993> 50K Wood, **1x** <:stone:1552248885311832064> 50K Stone'
            ]
        }],
        'rewards': []
    },
    'united_mind': {
        'id': 'united_mind',
        'name': 'United Mind',
        'description': 'Join forces with the alliance to crush the enemies!',
        'duration': 2,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': "um.png",
        'disclaimer': None,
        'tips': [],
        'informations': [],
        'details_lines': [
            'Help alliance members and donate to alliance research to earn rewards.'
        ],
        'tasks': [{
            'title': 'United Tasks',
            'description': None,
            'lines': [
                '• **Help alliance members 10 times**\n└ **1x** <:XP:1552249667977478174> 5,000 EXP, **1x** <:cab:1552248868576698368> 10K Food, **1x** <:wood:1552248876176637993> 10K Wood, **1x** <:stone:1552248885311832064> 10K Stone, **1x** <:SealOfSolidarity:1552955321084018770> Seal of Solidarity',
                '',
                '• **Help alliance members 20 times**\n└ **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **3x** <:cab:1552248868576698368> 10K Food, **3x** <:wood:1552248876176637993> 10K Wood, **3x** <:stone:1552248885311832064> 10K Stone, **2x** <:SealOfSolidarity:1552955321084018770> Seal of Solidarity',
                '',
                '• **Help alliance members 40 times**\n└ **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:cab:1552248868576698368> 50K Food, **1x** <:wood:1552248876176637993> 50K Wood, **1x** <:stone:1552248885311832064> 50K Stone, **3x** <:SealOfSolidarity:1552955321084018770> Seal of Solidarity',
                '',
                '• **Donate to alliance research 10 times**\n└ **1x** <:XP:1552249667977478174> 5,000 EXP, **5x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup, **5x** <:HealingAccelerator:1552248439260315729> 5m Healing Speedup, **1x** <:SealOfSolidarity:1552955321084018770> Seal of Solidarity',
                '',
                '• **Donate to alliance research 30 times**\n└ **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **10x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup, **10x** <:HealingAccelerator:1552248439260315729> 5m Healing Speedup, **2x** <:SealOfSolidarity:1552955321084018770> Seal of Solidarity',
                '',
                '• **Donate to alliance research 60 times**\n└ **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **15x** <:ResearchAccelerator:1552242731085201408> 5m Research Speedup, **15x** <:HealingAccelerator:1552248439260315729> 5m Healing Speedup, **3x** <:SealOfSolidarity:1552955321084018770> Seal of Solidarity'
            ]
        }],
        'rewards': []
    },
    'guardians-trial': {
        'id': 'guardians-trial',
        'name': "Guardian's Trial / GT",
        'description': 'Prove yourself worthy to be assigned as the Guardian of Harmony. Capture and hold the Temple of Corruption until the event ends.',
        'duration': 1,
        'repeat': 28,
        'start_date': '2026-10-30',
        'seed_start_date': None,
        'image': 'temple.png',
        'disclaimer': None,
        'tips': [],
        'informations': [
            "Guardian's Trial replaces the Temple War.",
            'Control of the Temple of Corruption may change hands several times; only the Alliance holding it when the event ends is credited with the win.'
        ],
        'details_lines': [
            '**[Overview]**',
            'Capture and hold the [Temple of Corruption] with your Alliance members until the end of the event.',
            '',
            '**[Schedule]**',
            "The Guardian's Trial starts every 28 days and lasts for 1 day. The first one started on October 30, 2026.",
            '',
            '**[Participation]**',
            "1. While the Guardian's Trial is not in progress, the [Temple of Corruption] is protected by a Shield.",
            "2. When the Guardian's Trial starts, the Shield disappears and the [Temple of Corruption] can be captured.",
            '',
            '**[Victory Conditions]**',
            "The Alliance holding the [Temple of Corruption] when the event ends wins the Guardian's Trial. Only the Alliance holding it at the end is credited with the win.",
            '',
            '**[Rewards]**',
            'Rewards are sent via in-game mail to all members of the winning Alliance (Winning Alliance Reward: **1x** Guardian Alliance Skin (14 days), **200x** Gem, **20x** Anima Crystal, **10x** Companion Material Custom Chest, **10x** Lv.5 Custom Resource Chest).'
        ],
        'tasks': [],
        'rewards': []
    },
    'temple-war': {
        'id': 'temple-war',
        'name': 'Temple War / TW',
        'description': 'The fate of this land is stirring once more. Battle for control of the Temple of Corruption and its surrounding territories.',
        'duration': 1,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': 'temple.png',
        'disclaimer': 'The Guardian of Harmony cannot be used during the Temple War.',
        # Guides that only apply to specific servers, keyed by server number.
        'server_guides': {
            1081: [
                '🤝 **Server 1081 alliances agreed to these Temple War rules:**',
                '',
                '**🛡️ Protected targets**',
                '• Do not attack cities, bases, alliance structures (anything with walls), gatherers or expeditions.',
                '',
                '**⚔️ Combat zones** (match your march power to the designated combat area)',
                '• Zone 1: up to 1M power (X:455 Y:477)',
                '• Zone 2: up to 2M power (X:455 Y:551)',
                '• Zone 3: up to 3M power (X:546 Y:563)',
                '• Open Battlefield: no power limit (X:552 Y:537)',
                '',
                '**🌾 Field combat only**',
                '• Attack or scout troops stationed in the field within the zones. Scout first and match heroes, benders and power. Anything goes in the Open Battlefield.',
                '• Troops defeated in the field are wounded, not retired.',
                '',
                '**🫂 Reinforcements & duels**',
                '• You may reinforce alliance members any time in the Open Battlefield.',
                '• Respect 1v1 duels arranged in world chat.',
                '',
                '🥳 **Most important rule: have fun!**'
            ]
        },
        'tips': [],
        'informations': [
            'Alliance coordination and strong rally formations are critical for success in the Temple War.',
            'The Temple of Corruption can only be captured during the event period, and only after the Chronicle of Harmony has ended.'
        ],
        'details_lines': [
            '**[Schedule]**',
            '1. Takes place every 2 weeks and lasts for 24 hours.',
            '2. The first event starts 14 days after the Chronicle of Harmony ends; the second begins at least 7 days after the first one ends, then every 2 weeks after that.',
            '',
            '**[War Points]**',
            "1. Earned by defeating other Leaders' troops in the territory surrounding the Temple of Corruption.",
            '2. Wounding/retiring an enemy Bender ➔ Tier 1: **2**, Tier 2: **4**, Tier 3: **12**, Tier 4: **32**, Tier 5: **80**, Tier 6: **200**, Tier 7: **492**.',
            '3. Having your own Bender wounded/retired by an enemy ➔ Tier 1: **1**, Tier 2: **2**, Tier 3: **6**, Tier 4: **16**, Tier 5: **40**, Tier 6: **100**, Tier 7: **246**.',
            '',
            '**[Territories]**',
            '1. War Points can be earned around the Lv.4 Gate, Lv.3 Base, Sanctuary, and the Temple of Corruption.',
            '2. Territory Points at the end of the event ➔ Lv.4 Gate: **1,500** each, Lv.3 Base: **300** each, Sanctuary: **1,500** each, Temple of Corruption: **10,000**.'
        ],
        'tasks': [],
        'rewards': [{
            'title': 'War Points Rewards',
            'description': "Alliance milestone rewards based on the alliance's total War Points.",
            'lines': [
                '• Reach **10,000+** War Points ➔ **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **1x** <:Accelerator:1552248439260315729> 1h Speedup',
                '• Reach **50,000+** War Points ➔ **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **2x** <:Accelerator:1552248439260315729> 1h Speedup',
                '• Reach **200,000+** War Points ➔ **2x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **3x** <:Accelerator:1552248439260315729> 1h Speedup',
                '• Reach **500,000+** War Points ➔ **2x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **4x** <:Accelerator:1552248439260315729> 1h Speedup',
                '• Reach **1,200,000+** War Points ➔ **3x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **5x** <:Accelerator:1552248439260315729> 1h Speedup',
                '• Reach **2,500,000+** War Points ➔ **3x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **6x** <:Accelerator:1552248439260315729> 1h Speedup',
                '• Reach **5,000,000+** War Points ➔ **4x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **7x** <:Accelerator:1552248439260315729> 1h Speedup',
                '• Reach **10,000,000+** War Points ➔ **4x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **8x** <:Accelerator:1552248439260315729> 1h Speedup',
                '• Reach **15,000,000+** War Points ➔ **5x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **9x** <:Accelerator:1552248439260315729> 1h Speedup',
                '• Reach **20,000,000+** War Points ➔ **5x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **10x** <:Accelerator:1552248439260315729> 1h Speedup'
            ]
        }, {
            'title': 'Territory Points Rewards',
            'description': "Additional alliance milestone rewards based on the Territory Points of the alliance's land around the Temple of Corruption.",
            'lines': [
                '• Reach **0+** Territory Points ➔ **2x** <:PurifiedEssence:1552248318329884732> Purified Essence, **2,000x** <:VerdantSplinter:1552248305029742604> Verdant Splinter',
                '• Reach **500+** Territory Points ➔ **4x** <:PurifiedEssence:1552248318329884732> Purified Essence, **4,000x** <:VerdantSplinter:1552248305029742604> Verdant Splinter',
                '• Reach **1,000+** Territory Points ➔ **6x** <:PurifiedEssence:1552248318329884732> Purified Essence, **6,000x** <:VerdantSplinter:1552248305029742604> Verdant Splinter',
                '• Reach **1,500+** Territory Points ➔ **8x** <:PurifiedEssence:1552248318329884732> Purified Essence, **8,000x** <:VerdantSplinter:1552248305029742604> Verdant Splinter',
                '• Reach **2,000+** Territory Points ➔ **10x** <:PurifiedEssence:1552248318329884732> Purified Essence, **10,000x** <:VerdantSplinter:1552248305029742604> Verdant Splinter',
                '• Reach **3,000+** Territory Points ➔ **15x** <:PurifiedEssence:1552248318329884732> Purified Essence, **15,000x** <:VerdantSplinter:1552248305029742604> Verdant Splinter',
                '• Reach **4,000+** Territory Points ➔ **20x** <:PurifiedEssence:1552248318329884732> Purified Essence, **20,000x** <:VerdantSplinter:1552248305029742604> Verdant Splinter',
                '• Reach **5,000+** Territory Points ➔ **25x** <:PurifiedEssence:1552248318329884732> Purified Essence, **25,000x** <:VerdantSplinter:1552248305029742604> Verdant Splinter',
                '• Reach **7,000+** Territory Points ➔ **30x** <:PurifiedEssence:1552248318329884732> Purified Essence, **30,000x** <:VerdantSplinter:1552248305029742604> Verdant Splinter',
                '• Reach **10,000+** Territory Points ➔ **40x** <:PurifiedEssence:1552248318329884732> Purified Essence, **40,000x** <:VerdantSplinter:1552248305029742604> Verdant Splinter'
            ]
        }, {
            'title': 'Leaderboard Rewards',
            'description': 'Awarded to alliance leaders who score at least 1,000,000 War Points during the event, ranked by individual War Points.',
            'lines': [
                '• **Rank 1** ➔ **5,000x** <:gem:1552242012663586866> Gem, **200x** <:HealingAccelerator:1552248439260315729> 1h Healing Speedup, **20x** 1.5M <:cab:1552248868576698368><:wood:1552248876176637993><:stone:1552248885311832064> Food/Wood/Stone',
                '• **Rank 2** ➔ **3,000x** <:gem:1552242012663586866> Gem, **150x** <:HealingAccelerator:1552248439260315729> 1h Healing Speedup, **15x** 1.5M <:cab:1552248868576698368><:wood:1552248876176637993><:stone:1552248885311832064> Food/Wood/Stone',
                '• **Rank 3** ➔ **2,000x** <:gem:1552242012663586866> Gem, **100x** <:HealingAccelerator:1552248439260315729> 1h Healing Speedup, **10x** 1.5M <:cab:1552248868576698368><:wood:1552248876176637993><:stone:1552248885311832064> Food/Wood/Stone',
                '• **Rank 4-10** ➔ **1,000x** <:gem:1552242012663586866> Gem, **80x** <:HealingAccelerator:1552248439260315729> 1h Healing Speedup, **7x** 1.5M <:cab:1552248868576698368><:wood:1552248876176637993><:stone:1552248885311832064> Food/Wood/Stone',
                '• **Rank 11-20** ➔ **500x** <:gem:1552242012663586866> Gem, **60x** <:HealingAccelerator:1552248439260315729> 1h Healing Speedup, **5x** 1.5M <:cab:1552248868576698368><:wood:1552248876176637993><:stone:1552248885311832064> Food/Wood/Stone',
                '• **Rank 21-50** ➔ **300x** <:gem:1552242012663586866> Gem, **40x** <:HealingAccelerator:1552248439260315729> 1h Healing Speedup, **3x** 1.5M <:cab:1552248868576698368><:wood:1552248876176637993><:stone:1552248885311832064> Food/Wood/Stone'
            ]
        }]
    },
    'glowworms-ruse': {
        'id': 'glowworms-ruse',
        'name': "Glowworm's Ruse",
        'description': "A large-scale war where Worlds clash head-on in the Land of the Abyss to stop Father Glowworm's resurrection.",
        'duration': 28,
        'repeat': 56,
        'start_date': '2026-10-03',
        'seed_start_date': None,
        'image': 'svs.png',
        'disclaimer': None,
        'tips': [],
        'informations': [
            'Each round lasts 28 days and returns every 8 weeks. The first round starts on October 3, 2026.',
            'Worlds with a World Age of 78 days or more at the start of a round take part automatically.',
            'Entering the Land of the Abyss requires Town Hall Lv.20 (and Chapter Quest 4). Anyone can join the Glowworm Prelude regardless of level.',
            'Alliances in the same Glowworm\'s Ruse World are labeled "Allies" but can still attack each other. War Points only come from battles against other Worlds.',
            "The Temple War was replaced by Guardian's Trial."
        ],
        'details_lines': [
            '**[Schedule]** (round of Oct 3)',
            '1. **Preview** (5 days, 10/03 ~ 10/07): participating Worlds are confirmed; Migration runs at the same time.',
            '2. **Grouping** (1 day, 10/08): groups are set, usually 4 Worlds each.',
            '3. **Grouping Results & Glowworm Prelude** (5 days, 10/09 ~ 10/13): results are revealed and the Prelude begins.',
            '4. **Land of the Abyss** (14 days, 10/14 ~ 10/27): relocate your City there to thwart the Ruse.',
            '5. **Conclusion** (3 days, 10/28 ~ 10/30): Leaders return to their original Worlds with rewards for their achievements. All exclusive research and buffs are reset.',
            '',
            '**[World Grouping]**',
            'Worlds aged 78+ days join automatically when the Preview begins and are split into Eras by World Age: Frontier (days 78~161), Clash (162~245), Conquest (246~329), Dominance (330~420), Mythic (421+).',
            'Within an Era, 4 Worlds are grouped by World Power (total Power of the top active Leaders). The highest Power group is the Ultimate Group with increased main rewards. Lower Power Worlds may form groups of 2 or 3 with reduced main rewards.',
            'High Power Worlds in a group become Upper Ring Worlds for Migration, decided on the first Migration day.',
            '',
            '**[Glowworm Prelude]**',
            'Four days of missions (10/09 ~ 10/12); day 5 is probably idle. Defeating Shattered Skulls and destroying Fortresses grants Prelude Supply and Reserve Boxes. Your World\'s ranking gives buffs in the Abyss (up to Total Damage +3% & Healing Cost Reduction +3%). See Tasks and Rewards.',
            '',
            'Use the Section menu for the Land of the Abyss, Strongholds & Invasion, Darkstone and Achievements & Rankings rules.'
        ],
        'tasks': [],
        'rewards': []
    },
    'vault-of-murong': {
        'id': 'vault-of-murong',
        'name': 'Vault of Murong',
        'description': 'Battle for control of the Vaults of Murong, ancient fortresses concealed by Murong, the Shattered Skulls\' King.',
        'duration': 1,
        'repeat': 'Unregularly',
        'start_date': None,
        'seed_start_date': None,
        'image': "murong.png",
        'disclaimer': None,
        'tips': [],
        'informations': [
            'Available on early-game servers; replaced by Murong\'s Grand Melee once a server finishes Chronicle of Harmony.',
            'Only Alliance R4/R5 officials can register the alliance, with registration open for 24 hours.',
            'To join, your City must have no troops outside, no wounded Benders in the Healing Center, no reinforcements in the Cooperation Center, no garrison battle in progress, and must not be on fire.'
        ],
        'details_lines': [
            'Every week, alliances battle for control of the Vault of Murong on a separate battle map. Joining grants your City a Shield for 1 hour.',
            '',
            '**[Rules]**',
            '1. Capture at least 2 of the 4 Posts to unlock the Vault.',
            '2. Hold the Vault for 15 minutes to secure the Final Capture.',
            '3. Territory Rewards are based on how many of Murong\'s structures your alliance controls at the end.',
            '4. Individual Rewards are based on how many enemy Benders you wound during the battle.'
        ],
        'tasks': [],
        'rewards': [{
            'title': 'Alliance Rewards',
            'description': "Based on the number of Murong's structures your alliance captures.",
            'lines': [
                "• Capture **1+** Murong's Structures ➔ **3x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **6x** <:Accelerator:1552248439260315729> 1h Speedup, **6x** 150K <:cab:1552248868576698368><:wood:1552248876176637993><:stone:1552248885311832064> Food/Wood/Stone",
                "• Capture **2+** Murong's Structures ➔ **4x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **8x** <:Accelerator:1552248439260315729> 1h Speedup, **8x** 150K <:cab:1552248868576698368><:wood:1552248876176637993><:stone:1552248885311832064> Food/Wood/Stone",
                "• Capture **3+** Murong's Structures ➔ **5x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **10x** <:Accelerator:1552248439260315729> 1h Speedup, **10x** 150K <:cab:1552248868576698368><:wood:1552248876176637993><:stone:1552248885311832064> Food/Wood/Stone",
                "• Capture **5+** Murong's Structures ➔ **6x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **12x** <:Accelerator:1552248439260315729> 1h Speedup, **12x** 150K <:cab:1552248868576698368><:wood:1552248876176637993><:stone:1552248885311832064> Food/Wood/Stone",
                "• Capture **7+** Murong's Structures ➔ **7x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **14x** <:Accelerator:1552248439260315729> 1h Speedup, **14x** 150K <:cab:1552248868576698368><:wood:1552248876176637993><:stone:1552248885311832064> Food/Wood/Stone",
                "• Capture **10+** Murong's Structures ➔ **8x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **16x** <:Accelerator:1552248439260315729> 1h Speedup, **16x** 150K <:cab:1552248868576698368><:wood:1552248876176637993><:stone:1552248885311832064> Food/Wood/Stone",
                "• Capture **15+** Murong's Structures ➔ **9x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **18x** <:Accelerator:1552248439260315729> 1h Speedup, **18x** 150K <:cab:1552248868576698368><:wood:1552248876176637993><:stone:1552248885311832064> Food/Wood/Stone",
                "• Capture **20+** Murong's Structures ➔ **10x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **20x** <:Accelerator:1552248439260315729> 1h Speedup, **20x** 150K <:cab:1552248868576698368><:wood:1552248876176637993><:stone:1552248885311832064> Food/Wood/Stone"
            ]
        }, {
            'title': 'Individual Rewards',
            'description': 'Based on the number of enemy Benders you wound during the Warzone.',
            'lines': [
                '• **2,000+** Points ➔ **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **2x** <:PurifiedEssence:1552248318329884732> Purified Essence, **200x** <:VerdantSplinter:1552248305029742604> Verdant Splinter',
                '• **4,000+** Points ➔ **2x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **4x** <:PurifiedEssence:1552248318329884732> Purified Essence, **400x** <:VerdantSplinter:1552248305029742604> Verdant Splinter',
                '• **8,000+** Points ➔ **3x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **6x** <:PurifiedEssence:1552248318329884732> Purified Essence, **600x** <:VerdantSplinter:1552248305029742604> Verdant Splinter',
                '• **20,000+** Points ➔ **4x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **8x** <:PurifiedEssence:1552248318329884732> Purified Essence, **800x** <:VerdantSplinter:1552248305029742604> Verdant Splinter',
                '• **40,000+** Points ➔ **5x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **10x** <:PurifiedEssence:1552248318329884732> Purified Essence, **1,000x** <:VerdantSplinter:1552248305029742604> Verdant Splinter',
                '• **72,000+** Points ➔ **6x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **12x** <:PurifiedEssence:1552248318329884732> Purified Essence, **1,200x** <:VerdantSplinter:1552248305029742604> Verdant Splinter',
                '• **120,000+** Points ➔ **7x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **14x** <:PurifiedEssence:1552248318329884732> Purified Essence, **1,400x** <:VerdantSplinter:1552248305029742604> Verdant Splinter',
                '• **200,000+** Points ➔ **8x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **16x** <:PurifiedEssence:1552248318329884732> Purified Essence, **1,600x** <:VerdantSplinter:1552248305029742604> Verdant Splinter',
                '• **300,000+** Points ➔ **9x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **18x** <:PurifiedEssence:1552248318329884732> Purified Essence, **1,800x** <:VerdantSplinter:1552248305029742604> Verdant Splinter',
                '• **400,000+** Points ➔ **10x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **20x** <:PurifiedEssence:1552248318329884732> Purified Essence, **2,000x** <:VerdantSplinter:1552248305029742604> Verdant Splinter'
            ]
        }, {
            'title': 'Final Capture Reward',
            'description': None,
            'lines': [
                '• **Final Capture Reward** ➔ <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge (**200x** Division A / **180x** Division B)\n└ Given to the alliance that wins each Warzone; distributed among members by the alliance leader during the result phase.'
            ]
        }]
    },
    'murongs-grand-melee': {
        'id': 'murongs-grand-melee',
        'name': "Murong's Grand Melee",
        'description': 'A cross-server War event that pits top alliances from different servers against each other, replacing the Vault of Murong on mature servers.',
        'duration': 1,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': "murong.png",
        'disclaimer': 'Schedule and rewards may change between servers.',
        'tips': [],
        'informations': [
            'Available on late-game servers once they graduate from Chronicle of Harmony.',
            'Alliance officials pick the participating members (up to 40 per alliance) and the preferred battle time.',
            'Matching is based on the combined Power of the selected members.'
        ],
        'details_lines': [
            'Held every two weeks, alliances from across servers clash in intense cross-server PvP battles for glory.',
            '',
            '**[Rules]**',
            '1. Alliance officials select up to 40 participating members and a preferred battle time.',
            '2. Matchmaking pairs alliances of similar combined Power.',
            '3. The winning alliance earns a limited-time Town Hall skin that lasts for 3 days.',
            '4. The losing alliance still receives a reward based on their performance.'
        ],
        'tasks': [],
        'rewards': [{
            'title': 'Alliance Rewards',
            'description': "Based on the number of Murong's structures your alliance captures.",
            'lines': [
                "• Capture **1+** Murong's Structures ➔ **3x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **6x** <:Accelerator:1552248439260315729> 1h Speedup, **6x** 150K <:cab:1552248868576698368><:wood:1552248876176637993><:stone:1552248885311832064> Food/Wood/Stone",
                "• Capture **2+** Murong's Structures ➔ **4x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **8x** <:Accelerator:1552248439260315729> 1h Speedup, **8x** 150K <:cab:1552248868576698368><:wood:1552248876176637993><:stone:1552248885311832064> Food/Wood/Stone",
                "• Capture **3+** Murong's Structures ➔ **5x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **10x** <:Accelerator:1552248439260315729> 1h Speedup, **10x** 150K <:cab:1552248868576698368><:wood:1552248876176637993><:stone:1552248885311832064> Food/Wood/Stone",
                "• Capture **5+** Murong's Structures ➔ **6x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **12x** <:Accelerator:1552248439260315729> 1h Speedup, **12x** 150K <:cab:1552248868576698368><:wood:1552248876176637993><:stone:1552248885311832064> Food/Wood/Stone",
                "• Capture **7+** Murong's Structures ➔ **7x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **14x** <:Accelerator:1552248439260315729> 1h Speedup, **14x** 150K <:cab:1552248868576698368><:wood:1552248876176637993><:stone:1552248885311832064> Food/Wood/Stone",
                "• Capture **10+** Murong's Structures ➔ **8x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **16x** <:Accelerator:1552248439260315729> 1h Speedup, **16x** 150K <:cab:1552248868576698368><:wood:1552248876176637993><:stone:1552248885311832064> Food/Wood/Stone",
                "• Capture **15+** Murong's Structures ➔ **9x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **18x** <:Accelerator:1552248439260315729> 1h Speedup, **18x** 150K <:cab:1552248868576698368><:wood:1552248876176637993><:stone:1552248885311832064> Food/Wood/Stone",
                "• Capture **20+** Murong's Structures ➔ **10x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **20x** <:Accelerator:1552248439260315729> 1h Speedup, **20x** 150K <:cab:1552248868576698368><:wood:1552248876176637993><:stone:1552248885311832064> Food/Wood/Stone"
            ]
        }, {
            'title': 'Individual Rewards',
            'description': 'Based on your Individual Points earned during the Warzone.',
            'lines': [
                '• **60,000+** Points ➔ **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **2x** <:PurifiedEssence:1552248318329884732> Purified Essence, **200x** <:VerdantSplinter:1552248305029742604> Verdant Splinter, **5x** <:coin:1552248845210091522> 75K Gold',
                '• **120,000+** Points ➔ **2x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **4x** <:PurifiedEssence:1552248318329884732> Purified Essence, **400x** <:VerdantSplinter:1552248305029742604> Verdant Splinter, **10x** <:coin:1552248845210091522> 75K Gold',
                '• **240,000+** Points ➔ **3x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **6x** <:PurifiedEssence:1552248318329884732> Purified Essence, **600x** <:VerdantSplinter:1552248305029742604> Verdant Splinter, **15x** <:coin:1552248845210091522> 75K Gold',
                '• **600,000+** Points ➔ **4x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **8x** <:PurifiedEssence:1552248318329884732> Purified Essence, **800x** <:VerdantSplinter:1552248305029742604> Verdant Splinter, **20x** <:coin:1552248845210091522> 75K Gold',
                '• **1,200,000+** Points ➔ **5x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **10x** <:PurifiedEssence:1552248318329884732> Purified Essence, **1,000x** <:VerdantSplinter:1552248305029742604> Verdant Splinter, **25x** <:coin:1552248845210091522> 75K Gold',
                '• **2,160,000+** Points ➔ **6x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **12x** <:PurifiedEssence:1552248318329884732> Purified Essence, **1,200x** <:VerdantSplinter:1552248305029742604> Verdant Splinter, **30x** <:coin:1552248845210091522> 75K Gold',
                '• **3,600,000+** Points ➔ **7x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **14x** <:PurifiedEssence:1552248318329884732> Purified Essence, **1,400x** <:VerdantSplinter:1552248305029742604> Verdant Splinter, **35x** <:coin:1552248845210091522> 75K Gold',
                '• **6,000,000+** Points ➔ **8x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **16x** <:PurifiedEssence:1552248318329884732> Purified Essence, **1,600x** <:VerdantSplinter:1552248305029742604> Verdant Splinter, **40x** <:coin:1552248845210091522> 75K Gold',
                '• **9,000,000+** Points ➔ **9x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **18x** <:PurifiedEssence:1552248318329884732> Purified Essence, **1,800x** <:VerdantSplinter:1552248305029742604> Verdant Splinter, **45x** <:coin:1552248845210091522> 75K Gold',
                '• **12,000,000+** Points ➔ **10x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **20x** <:PurifiedEssence:1552248318329884732> Purified Essence, **2,000x** <:VerdantSplinter:1552248305029742604> Verdant Splinter, **50x** <:coin:1552248845210091522> 75K Gold'
            ]
        }, {
            'title': 'Victory Rewards',
            'description': None,
            'lines': [
                '• **Winning Alliance Reward** ➔ 🏰 Town Hall Skin: "Dark Illusion Vault" (3 days)\n└ Given to every leader from the winning alliance who participated in the Warzone.',
                '• **Warzone MVP Reward** ➔ 🏷️ Name Tag: "Vault Dominator" (3 days)\n└ Given to the leader with the highest Individual Points among the winning alliance in the Warzone.',
                '• **Final Capture Reward** ➔ <:RewardChest:1552248338642894898> Item (varies by division, **250x** Division A / **200x** Division B)\n└ Given to the winning alliance; chosen and distributed by the alliance leader.'
            ]
        }]
    },
    'first-anniversary': {
        'id': 'first-anniversary',
        'name': 'First Anniversary',
        'description': 'Celebrate the first anniversary with special events and massive rewards!',
        'duration': 7,
        'repeat': 0,
        'start_date': None,
        'seed_start_date': None,
        'image': 'anniversary.png',
        'disclaimer': None,
        'tips': [
            'Log in every single day during the anniversary celebration to maximize your reward claims.',
            'Complete all special anniversary tasks early to secure exclusive commemorative items.'
        ],
        'informations': [
            'This is a special celebration event commemorating the game\'s first anniversary.'
        ],
        'details_lines': [
            'Join us in celebrating our 1-year milestone! Enjoy special login bonuses, limited-time tasks, and incredible rewards.'
        ],
        'tasks': [{
            'title': 'Anniversary Tasks',
            'description': None,
            'lines': [
                '• **Log in for 1 Day**\n└ **100x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,350 Gems',
                '',
                '• **Log in for 3 Days**\n└ **200x** <:gem:1552242012663586866> Gem, **3x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **180m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~4,050 Gems',
                '',
                '• **Log in for 7 Days**\n└ **500x** <:gem:1552242012663586866> Gem, **5x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **300m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~7,500 Gems'
            ]
        }],
        'rewards': [{
            'title': 'Anniversary Milestone Exchange',
            'description': None,
            'lines': [
                '• Complete all anniversary milestones ➔ **1x** 🏷️ "1st Anniversary" Name Tag, **1,000x** <:gem:1552242012663586866> Gem, **10x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **1,200min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~15,200 Gems'
            ]
        }]
    },
    'into-the-fray': {
        'id': 'into-the-fray',
        'name': 'Into the Fray',
        'description': 'Jump straight into the heat of battle and prove your combat prowess!',
        'duration': 3,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': None,
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [],
        'informations': [],
        'details_lines': [
            'Deploy your troops and engage enemy targets fiercely to complete combat objectives.'
        ],
        'tasks': [{
        }],
        'rewards': []
    },
    'new-world': {
        'id': 'new-world',
        'name': 'New World',
        'description': 'Explore and conquer the expanding horizons of the new world!',
        'duration': 5,
        'repeat': 0,
        'start_date': None,
        'seed_start_date': None,
        'image': None,
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [
            'Focus heavily on exploration and land expansion tasks to unlock advanced territory rewards quickly.'
        ],
        'informations': [
            'Designed to support new players and newly opened server regions as they explore expansion mechanics.'
        ],
        'details_lines': [
            'Venture into unmapped territory, expand your domain, and establish your legacy in a brand new world.'
        ],
        'tasks': [{
        }],
        'rewards': []
    },
    'tgl-crossserver': {
        'id': 'tgl-crossserver',
        'name': 'The Greatest Leader',
        'description': 'Do your best to prove that you are the greatest leader!',
        'duration': 5,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': {
            'SEED_A': '2026-04-06',
            'SEED_B': '2026-04-01',
            'SEED_C': '2026-04-08'
        },
        'image': 'tgl.png',
        'disclaimer': '\\* This is not a generic Legendary Spirit Shard. The Legendary Spirit Shard obtained depends on the current hero rotation (See information box above).\n\\*\\* Hero Power is excluded',
        'tips': [],
        'guide': [
            '🏆 **Strategy is key**, especially for free-to-play and low spenders!',
            '└ Pick which TGL heroes you really want, then go all in on one TGL in that hero\'s cycle.',
            '└ Start your research, recruitment and construction ahead of time.',
            '└ Save big upgrades for TGL.',
            '🏆 **Save up your items for this event:** resource items, speedups (excluding healing), scrolls, Spirit Shards/Badges, and gems for the Wheel of Fate.',
            '🏆 If you are going to spin the Wheel of Fate, do it on the day you make the most points.',
            '└ This way you maximise your daily rewards.',
            '🏆 If you are not going hard for a TGL, try and meet the daily goals.',
            '└ You might still get enough points for some shards!',
        ],
        'informations': [
            'The hero rotates after **every third event**.\nThe rotation for The Greatest Leader (Cross Server) is **Yangchen ➔ Roku ➔ Kuruk ➔ Zaheer ➔ Kuvira ➔ Jinora ➔ Desna & Eska ➔ Opal ➔ Bolin ➔ Ty Lee ➔ Mad King - King Bumi ➔ Kelsang**.'
        ],
        'details_lines': [
            'Determine the greatest leader in the world.',
            'Do your best to prove that you are the greatest leader!',
            '1. The event will take place every two weeks for a duration of 5 days.',
            '2. Each day during the event period, a different type of mission will be given.',
            '3. Daily rankings will be determined based on the scores gained according to the scoring rules.',
            "4. The strongest leader in the world is selected through the 'Overall Rank' that integrates all points accumulated during the event period.",
            '5. Leaders who achieve a ranking position will receive amazing awards.',
            'Power gained from Construction is only applied while the leader is online.',
            '',
            '**Event Rules:**',
            '**Stage I - Resource Gathering / Research / Bender Recruitment**',
            '- Per gathering 100 Food on the field: 3 Points',
            '- Per gathering 100 Wood on the field: 3 Points',
            '- Per gathering 100 Stone on the field: 3 Points',
            '- Per gathering 50 Gold on the field: 3 Points',
            '- Increase Power by 1 with Research or Bender Recruitment: 25 Points',
            '- Per 1 Lucky Ticket (Spin WoF): 150,000 Points',
            '',
            '**Stage II - Recruit Benders**',
            '- Per recruiting 1 bender (Tier-1): 25 Points',
            '- Per recruiting 1 bender (Tier-2): 50 Points',
            '- Per recruiting 1 bender (Tier-3): 75 Points',
            '- Per recruiting 1 bender (Tier-4): 100 Points',
            '- Per recruiting 1 bender (Tier-5): 150 Points',
            '- Per recruiting 1 bender (Tier-6): 350 Points',
            '- Per recruiting 1 bender (Tier-7): 700 Points',
            '- Per 1 Lucky Ticket (Spin WoF): 150,000 Points',
            '',
            '**Stage III - Hero Growth**',
            '- Use 1 Silver Scroll: 750 Points',
            '- Use 1 Golden Scroll: 1,500 Points',
            '- Use 1 Rare (blue) Hero Spirit Shard or Badge: 250 Points',
            '- Use 1 Epic (purple) Hero Spirit Shard or Badge: 1,250 Points',
            '- Use 1 Legendary (orange) Hero Spirit Shard or Badge: 50,000 Points',
            '- Per 1 Lucky Ticket (Spin WoF): 150,000 Points',
            '',
            '**Stage IV - Defeat Shattered Skulls / Destroy Fortresses / Construction / Bender Recruitment**',
            '- Defeat Shattered Skull Levels 1-5: 1,500 Points',
            '- Defeat Shattered Skull Levels 6-10: 1,800 Points',
            '- Defeat Shattered Skull Levels 11-15: 2,100 Points',
            '- Defeat Shattered Skull Levels 16-20: 2,400 Points',
            '- Defeat Shattered Skull Levels 21-25: 2,700 Points',
            '- Defeat Shattered Skull Levels 26-30: 3,000 Points',
            '- Defeat Shattered Skull Levels 31-35: 3,300 Points',
            '- Defeat Shattered Skull Levels 36-40: 3,600 Points',
            "- Destroy Shattered Skulls' Fortress Level 1: 10,000 Points",
            "- Destroy Shattered Skulls' Fortress Level 2: 12,000 Points",
            "- Destroy Shattered Skulls' Fortress Level 3: 14,000 Points",
            "- Destroy Shattered Skulls' Fortress Level 4: 16,000 Points",
            "- Destroy Shattered Skulls' Fortress Level 5: 18,000 Points",
            "- Destroy Shattered Skulls' Fortress Level 6: 20,000 Points",
            "- Destroy Shattered Skulls' Fortress Level 7: 22,000 Points",
            "- Destroy Shattered Skulls' Fortress Level 8: 24,000 Points",
            '- Increase Power by 1 with Construction or Bender Recruitment: 25 Points',
            '',
            '**Stage V - Increase Power**',
            '- Increase Power by 1: 20 Points',
            '*(Hero Power Excluded)*'
        ],
        'tasks': [
            {
                'title': 'Stage 1: Gathering / Research / Bender Recruitment',
                'description': '🏆 **Gather Resources:** 3pts per 100 <:cab:1552248868576698368> Food / <:wood:1552248876176637993> Wood / <:stone:1552248885311832064> Stone, 3pts per 50 <:coin:1552248845210091522> Gold\n🏆 **Research/Recruit Benders:** 25pts per 1 power increase\n🏆 **Spin WoF:** 150,000pts per ticket',
                'lines': [
                    '• **Gather 100,000 Resources from the Field**\n└ **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **50,000x** <:cab:1552248868576698368> Food, **50,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~250 Gems',
                    '',
                    '• **Gather 300,000 Resources from the Field**\n└ **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **100,000x** <:cab:1552248868576698368> Food, **100,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~750 Gems',
                    '',
                    '• **Gather 500,000 Resources from the Field**\n└ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **150,000x** <:cab:1552248868576698368> Food, **150,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~1,050 Gems',
                    '',
                    '• **Increase your Power by 30,000 with Research and Bender Recruitment**\n└ **50x** <:gem:1552242012663586866> Gem, **1x** <:RareSpiritBadge:1552240841471295589> Rare Spirit Badge, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **5min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~195 Gems',
                    '',
                    '• **Increase your Power by 60,000 with Research and Bender Recruitment**\n└ **100x** <:gem:1552242012663586866> Gem, **1x** <:RareSpiritBadge:1552240841471295589> Rare Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **60min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~700 Gems',
                    '',
                    '• **Increase your Power by 90,000 with Research and Bender Recruitment**\n└ **200x** <:gem:1552242012663586866> Gem, **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **120min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,520 Gems'
                ]
            },
            {
                'title': 'Stage 2: Recruitment',
                'description': '🏆 **Recruit Benders (pts per bender):** T1 25, T2 50, T3 75, T4 100, T5 150, T6 350, T7 700\n🏆 **Spin WoF:** 150,000pts per ticket',
                'lines': [
                    '• **Recruit 1,000 Tier 2 or Higher Benders**\n└ **30x** <:gem:1552242012663586866> Gem, **1x** <:RareSpiritBadge:1552240841471295589> Rare Spirit Badge, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **25min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~195 Gems',
                    '',
                    '• **Recruit 3,000 Tier 2 or Higher Benders**\n└ **60x** <:gem:1552242012663586866> Gem, **1x** <:RareSpiritBadge:1552240841471295589> Rare Spirit Badge, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **50min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~250 Gems',
                    '',
                    '• **Recruit 6,000 Tier 2 or Higher Benders**\n└ **90x** <:gem:1552242012663586866> Gem, **1x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **75min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~515 Gems',
                    '',
                    '• **Recruit 12,000 Tier 2 or Higher Benders**\n└ **120x** <:gem:1552242012663586866> Gem, **1x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **60min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~930 Gems',
                    '',
                    '• **Recruit 18,000 Tier 2 or Higher Benders**\n└ **150x** <:gem:1552242012663586866> Gem, **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **180min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,530 Gems',
                    '',
                    '• **Recruit 25,000 Tier 2 or Higher Benders**\n└ **200x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **300min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~2,000 Gems'
                ]
            },
            {
                'title': 'Stage 3: Hero Growth',
                'description': '🏆 **Use Scrolls:** <:SilverParchment:1552249257334145044> Silver 750pts, <:GoldenParchment:1552241998931427349> Golden 1,500pts\n🏆 **Upgrade Heroes (Shard/Badge):** <:RareSpiritBadge:1552240841471295589> Rare 250pts, <:EpicSpiritBadge:1552240858500440104> Epic 1,250pts, <:LegendarySpiritBadge:1552240437727731826> Legendary 50,000pts\n🏆 **Spin WoF:** 150,000pts per ticket',
                'lines': [
                    '• **Use 10 Silver Scrolls**\n└ **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **5x** <:SilverParchment:1552249257334145044> Silver Scroll, **1x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **60min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~615 Gems',
                    '',
                    '• **Use 10 Golden Scrolls**\n└ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **120min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~2,895 Gems',
                    '',
                    '• **Level Up 1 Hero Skill**\n└ **1x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **1x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **60min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~415 Gems',
                    '',
                    '• **Level Up 3 Hero Skills**\n└ **3x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **120min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,395 Gems',
                    '',
                    '• **Rank Up 1 Hero**\n└ **3x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **1x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **60min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~315 Gems',
                    '',
                    '• **Rank Up 3 Heros**\n└ **3x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **120min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,395 Gems'
                ]
            },
            {
                'title': "Stage 4: Defeat Shattered Skulls / Destroy Fortresses / Construction / Bender Recruitment",
                'description': '🏆 **Defeat Shattered Skulls:** Lv1-5 1,500pts, Lv6-10 1,800pts, Lv11-15 2,100pts, Lv16-20 2,400pts, Lv21-25 2,700pts, Lv26-30 3,000pts, Lv31-35 3,300pts, Lv36-40 3,600pts\n🏆 **Defeat Fortresses:** Lv1 10,000pts, Lv2 12,000pts, Lv3 14,000pts, Lv4 16,000pts, Lv5 18,000pts, Lv6 20,000pts, Lv7 22,000pts, Lv8 24,000pts\n🏆 **Upgrade Buildings/Recruit Benders:** 25pts per 1 power increase',
                'lines': [
                    '• **Defeat 10 Shattered Skulls**\n└ **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **1x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **1x** 🤝 Seal of Solidarity\n└ <:gem:1552242012663586866> ~165 Gems',
                    '',
                    '• **Defeat 20 Shattered Skulls**\n└ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **3x** 🤝 Seal of Solidarity\n└ <:gem:1552242012663586866> ~805 Gems',
                    '',
                    "• **Destroy 2 Shattered Skulls' Fortresses**\n└ **1x** <:RareSpiritBadge:1552240841471295589> Rare Spirit Badge, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **1x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **2x** 🤝 Seal of Solidarity\n└ <:gem:1552242012663586866> ~165 Gems",
                    '',
                    "• **Destroy 4 Shattered Skulls' Fortresses**\n└ **1x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **5x** 🤝 Seal of Solidarity\n└ <:gem:1552242012663586866> ~825 Gems",
                    '',
                    '• **Increase Power by 30,000 with Construction and Bender Recruitment**\n└ **50x** <:gem:1552242012663586866> Gem, **3x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **60min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~960 Gems',
                    '',
                    '• **Increase Power by 60,000 with Construction and Bender Recruitment**\n└ **100x** <:gem:1552242012663586866> Gem, **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **120min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,420 Gems'
                ]
            },
            {
                'title': 'Stage 5: Increase Total Combat Power',
                'description': '🏆 Upgrade buildings, do research, level up your companion, and recruit benders for overall power increase: 20pts per 1 power increase (Hero Power Excluded)',
                'lines': [
                    '• **Increase Power by 40,000\\*\\***\n└ **50x** <:gem:1552242012663586866> Gem, **1x** <:RareSpiritBadge:1552240841471295589> Rare Spirit Badge, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **25min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~215 Gems',
                    '',
                    '• **Increase Power by 80,000\\*\\***\n└ **100x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **50min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~300 Gems',
                    '',
                    '• **Increase Power by 120,000\\*\\***\n└ **150x** <:gem:1552242012663586866> Gem, **1x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **75min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~975 Gems',
                    '',
                    '• **Increase Power by 180,000\\*\\***\n└ **200x** <:gem:1552242012663586866> Gem, **1x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **120min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,070 Gems',
                    '',
                    '• **Increase Power by 240,000\\*\\***\n└ **250x** <:gem:1552242012663586866> Gem, **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **360min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,810 Gems',
                    '',
                    '• **Increase Power by 300,000\\*\\***\n└ **300x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **300min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~2,100 Gems'
                ]
            }
        ],
        'rewards': [
            {
                'title': 'Daily Reward',
                'description': None,
                'lines': [
                    '• **1** ➔ **20x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*, **500x** <:gem:1552242012663586866> Gem, **10x** <:mysticalore:1552242019248640043> Mystic Orb, **4,500,000x** <:cab:1552248868576698368> Food, **4,500,000x** <:wood:1552248876176637993> Wood, **4,500,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~39,000 Gems',
                    '• **2** ➔ **5x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*, **300x** <:gem:1552242012663586866> Gem, **8x** <:mysticalore:1552242019248640043> Mystic Orb, **3,750,000x** <:cab:1552248868576698368> Food, **3,750,000x** <:wood:1552248876176637993> Wood, **3,750,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~20,550 Gems',
                    '• **3** ➔ **2x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*, **200x** <:gem:1552242012663586866> Gem, **6x** <:mysticalore:1552242019248640043> Mystic Orb, **3,000,000x** <:cab:1552248868576698368> Food, **3,000,000x** <:wood:1552248876176637993> Wood, **3,000,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~14,200 Gems',
                    '• **4-5** ➔ **100x** <:gem:1552242012663586866> Gem, **5x** <:mysticalore:1552242019248640043> Mystic Orb, **2,250,000x** <:cab:1552248868576698368> Food, **2,250,000x** <:wood:1552248876176637993> Wood, **2,250,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~9,350 Gems',
                    '• **6-10** ➔ **50x** <:gem:1552242012663586866> Gem, **4x** <:mysticalore:1552242019248640043> Mystic Orb, **1,500,000x** <:cab:1552248868576698368> Food, **1,500,000x** <:wood:1552248876176637993> Wood, **1,500,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~6,550 Gems',
                    '• **11-15** ➔ **40x** <:gem:1552242012663586866> Gem, **3x** <:mysticalore:1552242019248640043> Mystic Orb, **1,050,000x** <:cab:1552248868576698368> Food, **1,050,000x** <:wood:1552248876176637993> Wood, **1,050,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~4,690 Gems',
                    '• **16-20** ➔ **30x** <:gem:1552242012663586866> Gem, **2x** <:mysticalore:1552242019248640043> Mystic Orb, **750,000x** <:cab:1552248868576698368> Food, **750,000x** <:wood:1552248876176637993> Wood, **750,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~3,280 Gems',
                    '• **21-25** ➔ **20x** <:gem:1552242012663586866> Gem, **1x** <:mysticalore:1552242019248640043> Mystic Orb, **600,000x** <:cab:1552248868576698368> Food, **600,000x** <:wood:1552248876176637993> Wood, **600,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~2,320 Gems',
                    '• **26-50** ➔ **15x** <:gem:1552242012663586866> Gem, **1x** <:mysticalore:1552242019248640043> Mystic Orb, **450,000x** <:cab:1552248868576698368> Food, **450,000x** <:wood:1552248876176637993> Wood, **450,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~1,865 Gems',
                    '• **51-100** ➔ **10x** <:gem:1552242012663586866> Gem, **1x** <:mysticalore:1552242019248640043> Mystic Orb, **300,000x** <:cab:1552248868576698368> Food, **300,000x** <:wood:1552248876176637993> Wood, **300,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~1,410 Gems',
                    '• **101-200** ➔ **5x** <:gem:1552242012663586866> Gem, **1x** <:mysticalore:1552242019248640043> Mystic Orb, **150,000x** <:cab:1552248868576698368> Food, **150,000x** <:wood:1552248876176637993> Wood, **150,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~955 Gems'
                ]
            },
            {
                'title': 'Overall Reward',
                'description': None,
                'lines': [
                    '• **1** ➔ **250x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*, **2,500x** <:gem:1552242012663586866> Gem, **25x** <:PurifiedEssence:1552248318329884732> Purified Essence, **2,500x** <:VerdantSplinter:1552248305029742604> Verdant Splinter, **3,000min** <:Accelerator:1552248439260315729> Speedup, **2,500x** <:forgecoin:1552248860754313266> Forge Coin\n└ <:gem:1552242012663586866> ~259,548 Gems',
                    '• **2** ➔ **200x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*, **2,000x** <:gem:1552242012663586866> Gem, **20x** <:PurifiedEssence:1552248318329884732> Purified Essence, **2,000x** <:VerdantSplinter:1552248305029742604> Verdant Splinter, **2,400min** <:Accelerator:1552248439260315729> Speedup, **2,000x** <:forgecoin:1552248860754313266> Forge Coin\n└ <:gem:1552242012663586866> ~207,638 Gems',
                    '• **3** ➔ **150x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*, **1,500x** <:gem:1552242012663586866> Gem, **15x** <:PurifiedEssence:1552248318329884732> Purified Essence, **1,500x** <:VerdantSplinter:1552248305029742604> Verdant Splinter, **1,800min** <:Accelerator:1552248439260315729> Speedup, **1,500x** <:forgecoin:1552248860754313266> Forge Coin\n└ <:gem:1552242012663586866> ~155,729 Gems',
                    '• **4-5** ➔ **100x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*, **1,000x** <:gem:1552242012663586866> Gem, **10x** <:PurifiedEssence:1552248318329884732> Purified Essence, **1,000x** <:VerdantSplinter:1552248305029742604> Verdant Splinter, **1,500min** <:Accelerator:1552248439260315729> Speedup, **1,000x** <:forgecoin:1552248860754313266> Forge Coin\n└ <:gem:1552242012663586866> ~104,119 Gems',
                    '• **6-10** ➔ **70x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*, **700x** <:gem:1552242012663586866> Gem, **7x** <:PurifiedEssence:1552248318329884732> Purified Essence, **700x** <:VerdantSplinter:1552248305029742604> Verdant Splinter, **1,200min** <:Accelerator:1552248439260315729> Speedup, **700x** <:forgecoin:1552248860754313266> Forge Coin\n└ <:gem:1552242012663586866> ~73,033 Gems',
                    '• **11-15** ➔ **50x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*, **500x** <:gem:1552242012663586866> Gem, **5x** <:PurifiedEssence:1552248318329884732> Purified Essence, **500x** <:VerdantSplinter:1552248305029742604> Verdant Splinter, **900min** <:Accelerator:1552248439260315729> Speedup, **500x** <:forgecoin:1552248860754313266> Forge Coin\n└ <:gem:1552242012663586866> ~52,210 Gems',
                    '• **16-20** ➔ **30x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*, **300x** <:gem:1552242012663586866> Gem, **3x** <:PurifiedEssence:1552248318329884732> Purified Essence, **300x** <:VerdantSplinter:1552248305029742604> Verdant Splinter, **600min** <:Accelerator:1552248439260315729> Speedup, **300x** <:forgecoin:1552248860754313266> Forge Coin\n└ <:gem:1552242012663586866> ~31,386 Gems',
                    '• **21-25** ➔ **20x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*, **200x** <:gem:1552242012663586866> Gem, **2x** <:PurifiedEssence:1552248318329884732> Purified Essence, **200x** <:VerdantSplinter:1552248305029742604> Verdant Splinter, **300min** <:Accelerator:1552248439260315729> Speedup, **200x** <:forgecoin:1552248860754313266> Forge Coin\n└ <:gem:1552242012663586866> ~20,824 Gems',
                    '• **26-50** ➔ **10x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*, **100x** <:gem:1552242012663586866> Gem, **1x** <:PurifiedEssence:1552248318329884732> Purified Essence, **100x** <:VerdantSplinter:1552248305029742604> Verdant Splinter, **180min** <:Accelerator:1552248439260315729> Speedup, **100x** <:forgecoin:1552248860754313266> Forge Coin\n└ <:gem:1552242012663586866> ~10,442 Gems',
                    '• **51-100** ➔ **5x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*, **50x** <:gem:1552242012663586866> Gem, **1x** <:PurifiedEssence:1552248318329884732> Purified Essence, **50x** <:VerdantSplinter:1552248305029742604> Verdant Splinter, **120min** <:Accelerator:1552248439260315729> Speedup, **50x** <:forgecoin:1552248860754313266> Forge Coin\n└ <:gem:1552242012663586866> ~5,280 Gems',
                    '• **101-200** ➔ **2x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*, **20x** <:gem:1552242012663586866> Gem, **1x** <:PurifiedEssence:1552248318329884732> Purified Essence, **20x** <:VerdantSplinter:1552248305029742604> Verdant Splinter, **60min** <:Accelerator:1552248439260315729> Speedup, **20x** <:forgecoin:1552248860754313266> Forge Coin\n└ <:gem:1552242012663586866> ~2,158 Gems'
                ]
            }
        ]
    },
    'tgl-single': {
        'id': 'tgl-single',
        'name': 'The Greatest Leader',
        'description': 'All the leaders in the world will strive with all their might for rankings.',
        'duration': 5,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': {
            'SEED_A': '2026-04-06', 
            'SEED_B': '2026-04-01', 
            'SEED_C': '2026-04-08'
        },
        'image': 'tgl.png',
        'disclaimer': '\\* This is not a generic Legendary Spirit Shard. The Legendary Spirit Shard obtained depends on the current hero rotation (See information box above).\n\\*\\* Hero Power is excluded',
        'tips': [],
        'guide': [
            '🏆 **Strategy is key**, especially for free-to-play and low spenders!',
            '└ Pick which TGL heroes you really want, then go all in on one TGL in that hero\'s cycle.',
            '└ Start your research, recruitment and construction ahead of time.',
            '└ Save big upgrades for TGL.',
            '🏆 **Save up your items for this event:** resource items, speedups (excluding healing), scrolls, Spirit Shards/Badges, and gems for the Wheel of Fate.',
            '🏆 If you are going to spin the Wheel of Fate, do it on the day you make the most points.',
            '└ This way you maximise your daily rewards.',
            '🏆 If you are not going hard for a TGL, try and meet the daily goals.',
            '└ You might still get enough points for some shards!',
        ],
        'informations': [
            'For the first 6 times, The Greatest Leader (TGL) only takes place on **your server**, after that the event will become [cross-server](tgl-crossserver).',
            'The hero rotates after **every third event**.\nThe rotation for The Greatest Leader (Single Server) is **Aang ➔ Amon**.'
        ],
        'details_lines': [
            'Determine the greatest leader in the world.',
            'Do your best to prove that you are the greatest leader!',
            '1. The event will take place every two weeks for a duration of 5 days.',
            '2. Each day during the event period, a different type of mission will be given.',
            '3. Daily rankings will be determined based on the scores gained according to the scoring rules.',
            "4. The strongest leader in the world is selected through the 'Overall Rank' that integrates all points accumulated during the event period.",
            '5. Leaders who achieve a ranking position will receive amazing awards.',
            'Power gained from Construction is only applied while the leader is online.',
            '',
            '**Event Rules:**',
            '**Stage I - Resource Gathering / Research / Bender Recruitment**',
            '- Per gathering 100 Food on the field: 3 Points',
            '- Per gathering 100 Wood on the field: 3 Points',
            '- Per gathering 100 Stone on the field: 3 Points',
            '- Per gathering 50 Gold on the field: 3 Points',
            '- Increase Power by 1 with Research or Bender Recruitment: 25 Points',
            '- Per 1 Lucky Ticket (Spin WoF): 150,000 Points',
            '',
            '**Stage II - Recruit Benders**',
            '- Per recruiting 1 bender (Tier-1): 25 Points',
            '- Per recruiting 1 bender (Tier-2): 50 Points',
            '- Per recruiting 1 bender (Tier-3): 75 Points',
            '- Per recruiting 1 bender (Tier-4): 100 Points',
            '- Per recruiting 1 bender (Tier-5): 150 Points',
            '- Per recruiting 1 bender (Tier-6): 350 Points',
            '- Per recruiting 1 bender (Tier-7): 700 Points',
            '- Per 1 Lucky Ticket (Spin WoF): 150,000 Points',
            '',
            '**Stage III - Hero Growth**',
            '- Use 1 Silver Scroll: 750 Points',
            '- Use 1 Golden Scroll: 1,500 Points',
            '- Use 1 Rare (blue) Hero Spirit Shard or Badge: 250 Points',
            '- Use 1 Epic (purple) Hero Spirit Shard or Badge: 1,250 Points',
            '- Use 1 Legendary (orange) Hero Spirit Shard or Badge: 50,000 Points',
            '- Per 1 Lucky Ticket (Spin WoF): 150,000 Points',
            '',
            '**Stage IV - Defeat Shattered Skulls / Destroy Fortresses / Construction / Bender Recruitment**',
            '- Defeat Shattered Skull Levels 1-5: 1,500 Points',
            '- Defeat Shattered Skull Levels 6-10: 1,800 Points',
            '- Defeat Shattered Skull Levels 11-15: 2,100 Points',
            '- Defeat Shattered Skull Levels 16-20: 2,400 Points',
            '- Defeat Shattered Skull Levels 21-25: 2,700 Points',
            '- Defeat Shattered Skull Levels 26-30: 3,000 Points',
            '- Defeat Shattered Skull Levels 31-35: 3,300 Points',
            '- Defeat Shattered Skull Levels 36-40: 3,600 Points',
            "- Destroy Shattered Skulls' Fortress Level 1: 10,000 Points",
            "- Destroy Shattered Skulls' Fortress Level 2: 12,000 Points",
            "- Destroy Shattered Skulls' Fortress Level 3: 14,000 Points",
            "- Destroy Shattered Skulls' Fortress Level 4: 16,000 Points",
            "- Destroy Shattered Skulls' Fortress Level 5: 18,000 Points",
            "- Destroy Shattered Skulls' Fortress Level 6: 20,000 Points",
            "- Destroy Shattered Skulls' Fortress Level 7: 22,000 Points",
            "- Destroy Shattered Skulls' Fortress Level 8: 24,000 Points",
            '- Increase Power by 1 with Construction or Bender Recruitment: 25 Points',
            '',
            '**Stage V - Increase Power**',
            '- Increase Power by 1: 20 Points',
            '*(Hero Power Excluded)*'
        ],
        'tasks': [
            {
                'title': 'Stage 1: Gathering / Research / Bender Recruitment',
                'description': '🏆 **Gather Resources:** 3pts per 100 <:cab:1552248868576698368> Food / <:wood:1552248876176637993> Wood / <:stone:1552248885311832064> Stone, 3pts per 50 <:coin:1552248845210091522> Gold\n🏆 **Research/Recruit Benders:** 25pts per 1 power increase\n🏆 **Spin WoF:** 150,000pts per ticket',
                'lines': [
                    '• **Gather 100,000 Resources from the Field**\n└ **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **50,000x** <:cab:1552248868576698368> Food, **50,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~250 Gems',
                    '',
                    '• **Gather 300,000 Resources from the Field**\n└ **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **100,000x** <:cab:1552248868576698368> Food, **100,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~750 Gems',
                    '',
                    '• **Gather 500,000 Resources from the Field**\n└ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **150,000x** <:cab:1552248868576698368> Food, **150,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~1,050 Gems',
                    '',
                    '• **Increase your Power by 30,000 with Research and Bender Recruitment**\n└ **50x** <:gem:1552242012663586866> Gem, **1x** <:RareSpiritBadge:1552240841471295589> Rare Spirit Badge, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **5min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~195 Gems',
                    '',
                    '• **Increase your Power by 60,000 with Research and Bender Recruitment**\n└ **100x** <:gem:1552242012663586866> Gem, **1x** <:RareSpiritBadge:1552240841471295589> Rare Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **60min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~700 Gems',
                    '',
                    '• **Increase your Power by 90,000 with Research and Bender Recruitment**\n└ **200x** <:gem:1552242012663586866> Gem, **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **120min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,520 Gems'
                ]
            },
            {
                'title': 'Stage 2: Recruitment',
                'description': '🏆 **Recruit Benders (pts per bender):** T1 25, T2 50, T3 75, T4 100, T5 150, T6 350, T7 700\n🏆 **Spin WoF:** 150,000pts per ticket',
                'lines': [
                    '• **Recruit 1,000 Tier 2 or Higher Benders**\n└ **30x** <:gem:1552242012663586866> Gem, **1x** <:RareSpiritBadge:1552240841471295589> Rare Spirit Badge, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **25min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~195 Gems',
                    '',
                    '• **Recruit 3,000 Tier 2 or Higher Benders**\n└ **60x** <:gem:1552242012663586866> Gem, **1x** <:RareSpiritBadge:1552240841471295589> Rare Spirit Badge, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **50min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~250 Gems',
                    '',
                    '• **Recruit 6,000 Tier 2 or Higher Benders**\n└ **90x** <:gem:1552242012663586866> Gem, **1x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **75min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~515 Gems',
                    '',
                    '• **Recruit 12,000 Tier 2 or Higher Benders**\n└ **120x** <:gem:1552242012663586866> Gem, **1x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **60min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~930 Gems',
                    '',
                    '• **Recruit 18,000 Tier 2 or Higher Benders**\n└ **150x** <:gem:1552242012663586866> Gem, **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **180min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,530 Gems',
                    '',
                    '• **Recruit 25,000 Tier 2 or Higher Benders**\n└ **200x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **300min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~2,000 Gems'
                ]
            },
            {
                'title': 'Stage 3: Hero Growth',
                'description': '🏆 **Use Scrolls:** <:SilverParchment:1552249257334145044> Silver 750pts, <:GoldenParchment:1552241998931427349> Golden 1,500pts\n🏆 **Upgrade Heroes (Shard/Badge):** <:RareSpiritBadge:1552240841471295589> Rare 250pts, <:EpicSpiritBadge:1552240858500440104> Epic 1,250pts, <:LegendarySpiritBadge:1552240437727731826> Legendary 50,000pts\n🏆 **Spin WoF:** 150,000pts per ticket',
                'lines': [
                    '• **Use 10 Silver Scrolls**\n└ **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **5x** <:SilverParchment:1552249257334145044> Silver Scroll, **1x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **60min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~615 Gems',
                    '',
                    '• **Use 10 Golden Scrolls**\n└ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **120min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~2,895 Gems',
                    '',
                    '• **Level Up 1 Hero Skill**\n└ **1x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **1x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **60min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~415 Gems',
                    '',
                    '• **Level Up 3 Hero Skills**\n└ **3x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **120min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,395 Gems',
                    '',
                    '• **Rank Up 1 Hero**\n└ **3x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **1x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **60min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~315 Gems',
                    '',
                    '• **Rank Up 3 Heros**\n└ **3x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **120min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,395 Gems'
                ]
            },
            {
                'title': "Stage 4: Defeat Shattered Skulls / Destroy Fortresses / Construction / Bender Recruitment",
                'description': '🏆 **Defeat Shattered Skulls:** Lv1-5 1,500pts, Lv6-10 1,800pts, Lv11-15 2,100pts, Lv16-20 2,400pts, Lv21-25 2,700pts, Lv26-30 3,000pts, Lv31-35 3,300pts, Lv36-40 3,600pts\n🏆 **Defeat Fortresses:** Lv1 10,000pts, Lv2 12,000pts, Lv3 14,000pts, Lv4 16,000pts, Lv5 18,000pts, Lv6 20,000pts, Lv7 22,000pts, Lv8 24,000pts\n🏆 **Upgrade Buildings/Recruit Benders:** 25pts per 1 power increase',
                'lines': [
                    '• **Defeat 10 Shattered Skulls**\n└ **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **1x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **1x** 🤝 Seal of Solidarity\n└ <:gem:1552242012663586866> ~165 Gems',
                    '',
                    '• **Defeat 20 Shattered Skulls**\n└ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **3x** 🤝 Seal of Solidarity\n└ <:gem:1552242012663586866> ~805 Gems',
                    '',
                    "• **Destroy 2 Shattered Skulls' Fortresses**\n└ **1x** <:RareSpiritBadge:1552240841471295589> Rare Spirit Badge, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **1x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **2x** 🤝 Seal of Solidarity\n└ <:gem:1552242012663586866> ~165 Gems",
                    '',
                    "• **Destroy 4 Shattered Skulls' Fortresses**\n└ **1x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **5x** 🤝 Seal of Solidarity\n└ <:gem:1552242012663586866> ~825 Gems",
                    '',
                    '• **Increase Power by 30,000 with Construction and Bender Recruitment**\n└ **50x** <:gem:1552242012663586866> Gem, **3x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **60min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~960 Gems',
                    '',
                    '• **Increase Power by 60,000 with Construction and Bender Recruitment**\n└ **100x** <:gem:1552242012663586866> Gem, **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **120min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,420 Gems'
                ]
            },
            {
                'title': 'Stage 5: Increase Total Combat Power',
                'description': '🏆 Upgrade buildings, do research, level up your companion, and recruit benders for overall power increase: 20pts per 1 power increase (Hero Power Excluded)',
                'lines': [
                    '• **Increase Power by 40,000\\*\\***\n└ **50x** <:gem:1552242012663586866> Gem, **1x** <:RareSpiritBadge:1552240841471295589> Rare Spirit Badge, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **25min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~215 Gems',
                    '',
                    '• **Increase Power by 80,000\\*\\***\n└ **100x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **50min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~300 Gems',
                    '',
                    '• **Increase Power by 120,000\\*\\***\n└ **150x** <:gem:1552242012663586866> Gem, **1x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **75min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~975 Gems',
                    '',
                    '• **Increase Power by 180,000\\*\\***\n└ **200x** <:gem:1552242012663586866> Gem, **1x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **120min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,070 Gems',
                    '',
                    '• **Increase Power by 240,000\\*\\***\n└ **250x** <:gem:1552242012663586866> Gem, **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **360min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,810 Gems',
                    '',
                    '• **Increase Power by 300,000\\*\\***\n└ **300x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **300min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~2,100 Gems'
                ]
            }
        ],
        'rewards': [
            {
                'title': 'Daily Reward',
                'description': None,
                'lines': [
                    '• **1** ➔ **10x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*, **500x** <:gem:1552242012663586866> Gem, **100x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **1,500,000x** <:cab:1552248868576698368> Food, **1,500,000x** <:wood:1552248876176637993> Wood, **1,500,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~15,500 Gems',
                    '• **2** ➔ **5x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*, **300x** <:gem:1552242012663586866> Gem, **80x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **1,250,000x** <:cab:1552248868576698368> Food, **1,250,000x** <:wood:1552248876176637993> Wood, **1,250,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~9,450 Gems',
                    '• **3** ➔ **2x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*, **200x** <:gem:1552242012663586866> Gem, **60x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **1,000,000x** <:cab:1552248868576698368> Food, **1,000,000x** <:wood:1552248876176637993> Wood, **1,000,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~5,500 Gems',
                    '• **4-5** ➔ **100x** <:gem:1552242012663586866> Gem, **40x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **750,000x** <:cab:1552248868576698368> Food, **750,000x** <:wood:1552248876176637993> Wood, **750,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~2,550 Gems',
                    '• **6-10** ➔ **50x** <:gem:1552242012663586866> Gem, **30x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **500,000x** <:cab:1552248868576698368> Food, **500,000x** <:wood:1552248876176637993> Wood, **500,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~1,700 Gems',
                    '• **11-15** ➔ **40x** <:gem:1552242012663586866> Gem, **20x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **250,000x** <:cab:1552248868576698368> Food, **250,000x** <:wood:1552248876176637993> Wood, **250,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~890 Gems',
                    '• **16-20** ➔ **30x** <:gem:1552242012663586866> Gem, **10x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **200,000x** <:cab:1552248868576698368> Food, **200,000x** <:wood:1552248876176637993> Wood, **200,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~680 Gems',
                    '• **21-25** ➔ **20x** <:gem:1552242012663586866> Gem, **5x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **150,000x** <:cab:1552248868576698368> Food, **150,000x** <:wood:1552248876176637993> Wood, **150,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~495 Gems',
                    '• **26-50** ➔ **10x** <:gem:1552242012663586866> Gem, **3x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **100,000x** <:cab:1552248868576698368> Food, **100,000x** <:wood:1552248876176637993> Wood, **100,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~325 Gems',
                    '• **51-100** ➔ **5x** <:gem:1552242012663586866> Gem, **2x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **50,000x** <:cab:1552248868576698368> Food, **50,000x** <:wood:1552248876176637993> Wood, **50,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~165 Gems'
                ]
            },
            {
                'title': 'Overall Reward',
                'description': None,
                'lines': [
                    '• **1** ➔ **200x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*, **2,000x** <:gem:1552242012663586866> Gem, **1,800min** <:Accelerator:1552248439260315729> Speedup, **5,000,000x** <:cab:1552248868576698368> Food, **5,000,000x** <:wood:1552248876176637993> Wood, **5,000,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~218,800 Gems',
                    '• **2** ➔ **150x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*, **1,500x** <:gem:1552242012663586866> Gem, **1,500min** <:Accelerator:1552248439260315729> Speedup, **4,000,000x** <:cab:1552248868576698368> Food, **4,000,000x** <:wood:1552248876176637993> Wood, **4,000,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~165,000 Gems',
                    '• **3** ➔ **100x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*, **1,000x** <:gem:1552242012663586866> Gem, **1,200min** <:Accelerator:1552248439260315729> Speedup, **3,500,000x** <:cab:1552248868576698368> Food, **3,500,000x** <:wood:1552248876176637993> Wood, **3,500,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~112,700 Gems',
                    '• **4-5** ➔ **70x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*, **700x** <:gem:1552242012663586866> Gem, **900min** <:Accelerator:1552248439260315729> Speedup, **3,000,000x** <:cab:1552248868576698368> Food, **3,000,000x** <:wood:1552248876176637993> Wood, **3,000,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~80,600 Gems',
                    '• **6-10** ➔ **50x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*, **500x** <:gem:1552242012663586866> Gem, **720min** <:Accelerator:1552248439260315729> Speedup, **2,500,000x** <:cab:1552248868576698368> Food, **2,500,000x** <:wood:1552248876176637993> Wood, **2,500,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~58,720 Gems',
                    '• **11-15** ➔ **30x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*, **300x** <:gem:1552242012663586866> Gem, **600min** <:Accelerator:1552248439260315729> Speedup, **2,000,000x** <:cab:1552248868576698368> Food, **2,000,000x** <:wood:1552248876176637993> Wood, **2,000,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~36,900 Gems',
                    '• **16-20** ➔ **20x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*, **200x** <:gem:1552242012663586866> Gem, **480min** <:Accelerator:1552248439260315729> Speedup, **1,500,000x** <:cab:1552248868576698368> Food, **1,500,000x** <:wood:1552248876176637993> Wood, **1,500,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~25,180 Gems',
                    '• **21-25** ➔ **10x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*, **100x** <:gem:1552242012663586866> Gem, **360min** <:Accelerator:1552248439260315729> Speedup, **1,000,000x** <:cab:1552248868576698368> Food, **1,000,000x** <:wood:1552248876176637993> Wood, **1,000,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~13,460 Gems',
                    '• **26-50** ➔ **5x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*, **50x** <:gem:1552242012663586866> Gem, **240min** <:Accelerator:1552248439260315729> Speedup, **500,000x** <:cab:1552248868576698368> Food, **500,000x** <:wood:1552248876176637993> Wood, **500,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~6,790 Gems',
                    '• **51-100** ➔ **2x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*, **20x** <:gem:1552242012663586866> Gem, **120min** <:Accelerator:1552248439260315729> Speedup, **250,000x** <:cab:1552248868576698368> Food, **250,000x** <:wood:1552248876176637993> Wood, **250,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~2,890 Gems'
                ]
            }
        ]
    },
    'wheel-of-fate': {
        'id': 'wheel-of-fate',
        'name': 'Wheel of Fate',
        'description': 'Predict your fate with Wheel of Fate!',
        'duration': 3,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': {
            'SEED_A': '2026-04-06',
            'SEED_B': '2026-04-01',
            'SEED_C': '2026-04-08'
        },
        'image': 'wheel.png',
        'disclaimer': '\\* This is not a generic Legendary Spirit Shard. The Legendary Spirit Shard obtained depends on the current hero rotation (See information box above).',
        'tips': [
            'Other than during the Lotus Event, there is no way to get the specific Legendary Spirit Shards from the Wheel of Fate.\nThis **is** a Fear of Missing Out (FOMO) event.',
            'You can use up to 100 Lucky Tickets each day, for a total of 300 Lucky Tickets per event.',
            'The $100 bundle available in the shop during this event can be purchased up to 3 times.',
            "Lucky Tickets carry over to the next event, so don't stress about using all of them in a single event.",
            'The average reward for a single spin is 1,744 Gems, and one spin costs 400 Gems.',
            'The Wheel of Fate runs during [The Greatest Leader (Single Server)](tgl-single) and [The Greatest Leader (Cross Server)](tgl-single). You can get up to 15M points each day by using all of your Lucky Tickets, which gives you an incredible boost for TGL.'
        ],
        'informations': [
            'During the Wheel of Fate event, you can spin the wheel by using Lucky Tickets.',
            'The Wheel of Fate resets every day at 00:00 UTC, for 3 days.',
            'The hero rotates after **every third event**.\nThe rotation for the Wheel of Fate is **Uncle Iroh ➔ King Bumi ➔ Painted Lady Katara ➔ Fire Nation Aang ➔ Avatar Hunter Zuko ➔ White Wolf Sokka ➔ Mako ➔ Lady Beifong Toph ➔ Ozai ➔ Disguised Equalist Korra**'
        ],
        'details_lines': [],
        'tasks': [],
        'rewards': [
            {
                'title': 'Spin drop rates',
                'description': None,
                'lines': [
                    '• **5x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*\n└ <:gem:1552242012663586866> ~5,000 Gems ➔ **2%**',
                    '• **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard\n└ <:gem:1552242012663586866> ~1,000 Gems ➔ **5%**',
                    '• **2,500,000x** <:cab:1552248868576698368> Food\n└ <:gem:1552242012663586866> ~2,500 Gems ➔ **6%**',
                    '• **2,500,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~2,500 Gems ➔ **6%**',
                    '• **2,500,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~2,500 Gems ➔ **6%**',
                    '• **1,250,000x** <:coin:1552248845210091522> Gold\n└ <:gem:1552242012663586866> ~2,500 Gems ➔ **6%**',
                    '• **2,400min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~2,400 Gems ➔ **10%**',
                    '• **2x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge\n└ <:gem:1552242012663586866> ~1,400 Gems ➔ **12%**',
                    '• **1,200min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,200 Gems ➔ **22%**',
                    '• **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*\n└ <:gem:1552242012663586866> ~1,000 Gems ➔ **25%**'
                ]
            },
            {
                'title': 'Spin rewards',
                'description': 'Only available once every Wheel event.',
                'lines': [
                    '• Use **10** Spins ➔ **5x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*\n└ <:gem:1552242012663586866> ~5,000 Gems',
                    '• Use **25** Spins ➔ **10x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*\n└ <:gem:1552242012663586866> ~10,000 Gems',
                    '• Use **45** Spins ➔ **15x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*, **10x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge\n└ <:gem:1552242012663586866> ~22,000 Gems',
                    '• Use **75** Spins ➔ **20x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*, **15x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge\n└ <:gem:1552242012663586866> ~30,500 Gems',
                    '• Use **100** Spins ➔ **30x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard*, **20x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge\n└ <:gem:1552242012663586866> ~44,000 Gems'
                ]
            }
        ]
    }
}

# Per-stage tips for The Greatest Leader, shown in the daily stage reminder (stage number -> lines).
TGL_STAGE_TIPS: dict[int, list[str]] = {
    1: [
        '🏆 Start gathering before the event begins and collect as soon as it starts.',
        '🏆 Use gathering boosts.',
        '🏆 Send your gatherers to the resource they are optimised for.',
        '🏆 Start research ahead of time so it finishes right when the event starts.',
        '└ Best research: level 4/5 on 5-level research, level 8/9/10 on 10-level research, and bender tier upgrades.',
        '🏆 Always train your highest available bender tier to maximise points!',
        '└ Upgrading benders to a higher tier can be done in larger batches, which is more time and cost effective.',
        '└ However, if you can only finish one batch, a new one gives more points!',
        '🏆 Start training benders before the stage begins so you can collect them as soon as it starts.',
    ],
    2: [
        '🏆 Always train your highest available bender tier to maximise points!',
        '└ Never train T1. They don\'t count towards the goals.',
        '└ Upgrading benders to a higher tier can be done in larger batches, which is more time and cost effective.',
        '🏆 Start training benders before the stage begins so you can collect them as soon as it starts.',
    ],
    3: [
        '🏆 Minimise your use of scrolls and hero upgrade items outside of TGL.',
        '└ Only use the scrolls needed to meet other event goals.',
        '└ Try to save legendary hero unlocks for this event. Those Spirit Shards count too!',
        '🏆 For your own sanity, use all your scrolls (and Wheel of Fate spins) first, then move on to upgrading heroes 😉',
        '└ Check your inventory for supply boxes. They can contain scrolls!',
    ],
    4: [
        '🏆 Target the highest available level Shattered Skulls and Fortresses for maximum points.',
        '└ Hitting one Shattered Skull with multiple troops counts as one hit per troop.',
        '└ Only target the 20 Shattered Skulls needed for the goal rewards, and put the rest of your AP into Fortress rallies.',
        '└ Coordinate rally times with your alliance members to take down enemy Fortresses effectively.',
        '🏆 Start 2 builds ahead of time so they finish right when the event starts.',
        '└ Pay 100 gems to open the second construction queue if you don\'t have the construction bundle.',
        '└ Best upgrades: Town Hall, walls, healing centres and refineries.',
        '🏆 Always train your highest available bender tier to maximise points!',
        '└ Upgrading benders to a higher tier can be done in larger batches, which is more time and cost effective.',
        '└ However, if you can only finish one batch, a new one gives more points!',
        '🏆 Start training benders before the stage begins so you can collect them as soon as it starts.',
    ],
    5: [
        '🏆 **This last stage gives the fewest points overall, so try to maximise your earlier stages instead.**',
        '🏆 Start 2 builds ahead of time so they finish right when this day starts.',
        '└ Pay 100 gems to open the second construction queue if you don\'t have the construction bundle.',
        '└ Best upgrades: Town Hall, walls, healing centres and refineries.',
        '🏆 Start research ahead of time so it finishes right when this day starts.',
        '└ Best research: level 4/5 on 5-level research, level 8/9/10 on 10-level research, and bender tier upgrades.',
        '🏆 Always train your highest available bender tier to maximise points!',
        '└ Upgrading benders to a higher tier can be done in larger batches, which is more time and cost effective.',
        '└ However, if you can only finish one batch, a new one gives more points!',
        '🏆 Start training benders before the stage begins so you can collect them as soon as it starts.',
        '🏆 Always save your companion upgrades for a power-up event!',
    ],
}
for _event_id in ('tgl-single', 'tgl-crossserver'):
    EVENT_CONTENT[_event_id]['stage_tips'] = TGL_STAGE_TIPS


# Glowworm Prelude: 4 daily missions plus a world ranking (buffs in the Land of the Abyss) and an individual ranking.
# An empty value falls back to the plain item name (Prelude Supply Box has no emoji yet).
PRELUDE_EMOJI = {
    'gem': '<:gem:1552242012663586866>',
    'anima': '<:anima_crystal:1558723363516711023>',
    'companion_chest': '<:companion_chest:1558723709961769001>',
    'healing': '<:HealingAccelerator:1552248439260315729>',
    'resource_chest': '<:resource_chest:1558724958585229374>',
    'supply_box': '<:box_svs_common:1558725801531285565>',     # Prelude Supply Box (Shattered Skulls)
    'reserve_box': '<:box_svs_advanced:1558725571033309224>',  # Prelude Reserve Box (Fortresses)
    'verdant': '<:VerdantSplinter:1552248305029742604>',
    'essence': '<:PurifiedEssence:1552248318329884732>',
    'construction': '<:ConstructionAccelerator:1552242714815373353>',
    'recruitment': '<:RecruitmentAccelerator:1552242719181639692>',
    'research': '<:ResearchAccelerator:1552242731085201408>',
    'food': '<:cab:1552248868576698368>',
    'wood': '<:wood:1552248876176637993>',
    'stone': '<:stone:1552248885311832064>',
    'gold': '<:coin:1552248845210091522>',
    'sacred_fruit': '<:sacred_fruit:1554451440427212812>',
    'sacred_dew': '<:sacred_dew:1554451438497832990>',
    'sacred_glyph': '<:sacred_glyph:1554451442427891722>',
    'honor': '<:honor_point:1559845319729217546>',
    'svs_point': '<:svs_daily_point:1559862241430478909>',
    'darkstone': '<:darkstone:1559841684932788355>',
    'gear_chest': '<:gear_custom_chest:1559847979563749456>',
    'spirit_shard': '<:SpiritFragment:1552242006871376002>',      # Legendary Spirit Shard
    'spirit_badge': '<:LegendarySpiritBadge:1552240437727731826>',  # Legendary Spirit Badge
}


def _prelude_emoji(key: str) -> str:
    emoji = PRELUDE_EMOJI[key]
    return f'{emoji} ' if emoji else ''


# Prelude Supply Box drop pool (item key, label, amount, chance %). The listed chances add up to 100%.
PRELUDE_SUPPLY_BOX = [
    ('anima', 'Anima Crystal', 5, 10),
    ('sacred_fruit', 'Sacred Fruit', 1, 5),
    ('sacred_dew', 'Sacred Dew', 1, 1),
    ('sacred_glyph', 'Sacred Glyph', 1, 1),
    ('verdant', 'Verdant Splinter', 50, 5),
    ('essence', 'Purified Essence', 1, 1),
    ('construction', 'Construction Speedup 5m', 2, 7),
    ('recruitment', 'Recruitment Speedup 5m', 2, 10),
    ('research', 'Research Speedup 5m', 2, 10),
    ('healing', 'Healing Speedup 5m', 2, 10),
    ('food', '50,000 Food', 1, 10),
    ('wood', '50,000 Wood', 1, 10),
    ('stone', '50,000 Stone', 1, 10),
    ('gold', '25,000 Gold', 1, 10),
]


def _prelude_box_line(key: str, label: str, amount: int, chance: int) -> str:
    return f"• **{amount}x** {_prelude_emoji(key)}{label} ➔ **{chance}%**"


# Prelude Reserve Box drop pool (Fortresses), same item order as the Supply Box. The chances add up to 100%.
PRELUDE_RESERVE_BOX = [
    ('anima', 'Anima Crystal', 10, 15),
    ('sacred_fruit', 'Sacred Fruit', 2, 10),
    ('sacred_dew', 'Sacred Dew', 1, 3),
    ('sacred_glyph', 'Sacred Glyph', 1, 3),
    ('verdant', 'Verdant Splinter', 100, 12),
    ('essence', 'Purified Essence', 1, 3),
    ('construction', 'Construction Speedup 5m', 5, 5),
    ('recruitment', 'Recruitment Speedup 5m', 5, 7),
    ('research', 'Research Speedup 5m', 5, 7),
    ('healing', 'Healing Speedup 5m', 5, 7),
    ('food', '150K Food', 1, 7),
    ('wood', '150K Wood', 1, 7),
    ('stone', '150K Stone', 1, 7),
    ('gold', '75,000 Gold', 1, 7),
]


# (rank, gems, anima crystals, companion material chests, 1h healing speedups, Lv.5 resource chests)
PRELUDE_INDIVIDUAL_REWARDS = [
    ('1', 2500, 1000, 200, 150, 150),
    ('2', 2000, 800, 150, 100, 100),
    ('3', 1500, 600, 120, 80, 80),
    ('4-5', 1000, 500, 100, 60, 60),
    ('6-10', 700, 400, 70, 50, 50),
    ('11-15', 500, 300, 50, 40, 40),
    ('16-20', 300, 200, 30, 30, 30),
    ('21-25', 200, 100, 20, 20, 20),
    ('26-50', 100, 50, 10, 10, 10),
    ('51-100', 50, 30, 5, 5, 5),
    ('101-200', 20, 20, 2, 2, 2),
]


def _prelude_reward_line(rank: str, gems: int, anima: int, chest: int, healing: int, resources: int) -> str:
    return (
        f"• **{rank}** ➔ **{gems:,}x** {_prelude_emoji('gem')}Gem, "
        f"**{anima:,}x** {_prelude_emoji('anima')}Anima Crystal, "
        f"**{chest:,}x** {_prelude_emoji('companion_chest')}Companion Material Custom Chest, "
        f"**{healing:,}x** {_prelude_emoji('healing')}1h Healing Speedup, "
        f"**{resources:,}x** {_prelude_emoji('resource_chest')}Lv.5 Custom Resource Chest"
    )


_PRELUDE = {
    'id': 'glowworm-prelude',
    'name': 'Glowworm Prelude',
    'description': "Recruit Benders and grow your city to prepare for the massive battle of Glowworm's Ruse.",
    'duration': 4,
    'repeat': 56,
    'start_date': '2026-10-03',
    'seed_start_date': None,
    'image': 'svs.png',
    'disclaimer': 'Day 5 of the Grouping Results window is probably idle (not confirmed yet).',
    'tips': [],
    'guide': [
        '🏆 **Strategy is key**, especially for free-to-play and low spenders!',
        '└ Your points count twice: for your Individual Ranking and, added to every Leader in your World, for the World Ranking buffs you take into the Land of the Abyss.',
        '└ You need at least 1,000,000 points for any ranking rewards.',
        '└ Start your research, recruitment and construction ahead of time.',
        '└ Save big upgrades for the Prelude.',
        '🏆 **Save up your items for this event:** speedups (excluding healing), resources for bender training, and your Shattered Skull and Fortress attacks.',
        '🏆 Each day has a different mission, so save the matching actions for that day.',
        '└ Day 1: Shattered Skulls, Day 2: bender recruitment, Day 3: Fortresses, Day 4: Power.',
        '🏆 Skulls drop Prelude Supply Boxes and Fortresses drop Prelude Reserve Boxes. Open them for Anima Crystals, Sacred items and speedups.',
        '🏆 Power gained from Construction only counts while you are online.',
    ],
    'informations': [
        'Missions unlock each day for 4 days. Rewards can be claimed when the Land of the Abyss opens.',
        "You compete against Leaders from other Worlds in the same group. Each World's ranking points are based on "
        'the cumulative points of all its Leaders.',
        'Anyone can join the Prelude regardless of level. The supplies earned (Prelude Supply Boxes and Prelude '
        "Reserve Boxes) prepare you for Glowworm's Ruse.",
    ],
    'details_lines': [
        'Recruit Benders and grow your city to prepare for the massive battle!',
        "Defeat Shattered Skulls or destroy Shattered Skulls' Fortress during the event to earn Prelude Supply Boxes "
        "and Prelude Reserve Boxes needed to prepare for Glowworm's Ruse.",
        'Your cumulative points throughout the event decide your individual ranking against Leaders from other '
        'Worlds in the same group. Each World also gets World Ranking Points from the cumulative points of all '
        'its Leaders.',
        'You must earn at least 1,000,000 points to receive ranking rewards.',
        'Power gained from Construction is only applied while the Leader is online.',
        '',
        '**Event Rules:**',
        '**Day 1 - Ember of Resolve**',
        '- Defeat Shattered Skull Levels 1-5: 6,000 Points',
        '- Defeat Shattered Skull Levels 6-10: 7,200 Points',
        '- Defeat Shattered Skull Levels 11-15: 8,400 Points',
        '- Defeat Shattered Skull Levels 16-20: 9,600 Points',
        '- Defeat Shattered Skull Levels 21-25: 10,800 Points',
        '- Defeat Shattered Skull Levels 26-30: 12,000 Points',
        '- Defeat Shattered Skull Levels 31-35: 13,200 Points',
        '- Defeat Shattered Skull Levels 36-40: 14,400 Points',
        '',
        '**Day 2 - Thorough Preparation**',
        '- Per recruiting 1 bender (Tier-1): 20 Points',
        '- Per recruiting 1 bender (Tier-2): 40 Points',
        '- Per recruiting 1 bender (Tier-3): 65 Points',
        '- Per recruiting 1 bender (Tier-4): 80 Points',
        '- Per recruiting 1 bender (Tier-5): 120 Points',
        '- Per recruiting 1 bender (Tier-6): 200 Points',
        '- Per recruiting 1 bender (Tier-7): 400 Points',
        '',
        '**Day 3 - United Power**',
        "- Destroy Shattered Skulls' Fortress Level 1: 40,000 Points",
        "- Destroy Shattered Skulls' Fortress Level 2: 48,000 Points",
        "- Destroy Shattered Skulls' Fortress Level 3: 56,000 Points",
        "- Destroy Shattered Skulls' Fortress Level 4: 64,000 Points",
        "- Destroy Shattered Skulls' Fortress Level 5: 72,000 Points",
        "- Destroy Shattered Skulls' Fortress Level 6: 80,000 Points",
        "- Destroy Shattered Skulls' Fortress Level 7: 88,000 Points",
        "- Destroy Shattered Skulls' Fortress Level 8: 96,000 Points",
        '',
        '**Day 4 - Final Check**',
        '- Increase Power by 1: 20 Points',
    ],
    'tasks': [
        {
            'title': 'Prelude Day 1: Ember of Resolve',
            'description': '🏆 **Defeat Shattered Skulls** (points per kill by level)\n'
                           f"{_prelude_emoji('supply_box')}Every kill also drops a **Prelude Supply Box** (see Rewards for its drops)",
            'lines': [
                '• **Levels 1-5** ➔ 6,000 pts',
                '• **Levels 6-10** ➔ 7,200 pts',
                '• **Levels 11-15** ➔ 8,400 pts',
                '• **Levels 16-20** ➔ 9,600 pts',
                '• **Levels 21-25** ➔ 10,800 pts',
                '• **Levels 26-30** ➔ 12,000 pts',
                '• **Levels 31-35** ➔ 13,200 pts',
                '• **Levels 36-40** ➔ 14,400 pts',
            ],
        },
        {
            'title': 'Prelude Day 2: Thorough Preparation',
            'description': '🏆 **Recruit Benders (pts per bender):** T1 20, T2 40, T3 65, T4 80, T5 120, T6 200, T7 400',
            'lines': [
                '• **Tier 1** ➔ 20 pts',
                '• **Tier 2** ➔ 40 pts',
                '• **Tier 3** ➔ 65 pts',
                '• **Tier 4** ➔ 80 pts',
                '• **Tier 5** ➔ 120 pts',
                '• **Tier 6** ➔ 200 pts',
                '• **Tier 7** ➔ 400 pts',
            ],
        },
        {
            'title': 'Prelude Day 3: United Power',
            'description': "🏆 **Destroy Shattered Skulls' Fortresses** (points per Fortress by level)\n"
                           f"{_prelude_emoji('reserve_box')}Every Fortress also drops a **Prelude Reserve Box** (see Rewards for its drops)",
            'lines': [
                '• **Level 1** ➔ 40,000 pts',
                '• **Level 2** ➔ 48,000 pts',
                '• **Level 3** ➔ 56,000 pts',
                '• **Level 4** ➔ 64,000 pts',
                '• **Level 5** ➔ 72,000 pts',
                '• **Level 6** ➔ 80,000 pts',
                '• **Level 7** ➔ 88,000 pts',
                '• **Level 8** ➔ 96,000 pts',
            ],
        },
        {
            'title': 'Prelude Day 4: Final Check',
            'description': '🏆 Upgrade buildings, do research and recruit benders for overall power increase: '
                           '20pts per 1 power increase',
            'lines': [
                '• **Increase Power by 1** ➔ 20 pts',
            ],
        },
    ],
    'rewards': [
        {
            'title': 'Prelude World Ranking',
            'description': "Buffs are applied according to your World's Ranking when you enter the Land of the Abyss "
                           "and last for the duration of Glowworm's Ruse.",
            'lines': [
                '• **1** ➔ **Total Damage +3%**, **Healing Cost Reduction +3%**',
                '• **2** ➔ **Total Damage +2%**, **Healing Cost Reduction +2%**',
                '• **3** ➔ **Total Damage +1%**, **Healing Cost Reduction +1%**',
                '• **4** ➔ **Troop Marching Speed +20%**',
            ],
        },
        {
            'title': 'Prelude Supply Box',
            'description': f"{_prelude_emoji('supply_box')}Dropped by Shattered Skulls. Opening one gives a random "
                           'reward with these chances.',
            'lines': [_prelude_box_line(*row) for row in PRELUDE_SUPPLY_BOX],
        },
        {
            'title': 'Prelude Reserve Box',
            'description': f"{_prelude_emoji('reserve_box')}Dropped by Shattered Skulls' Fortresses. Opening one gives a "
                           'random reward with these chances.',
            'lines': [_prelude_box_line(*row) for row in PRELUDE_RESERVE_BOX],
        },
        {
            'title': 'Prelude Individual Ranking',
            'description': 'Requires at least 1,000,000 points. Claimed when the Land of the Abyss opens.',
            'lines': [_prelude_reward_line(*row) for row in PRELUDE_INDIVIDUAL_REWARDS],
        },
    ],
}

# Per-day tips for the Glowworm Prelude, shown in the daily stage reminder (day number -> lines).
PRELUDE_STAGE_TIPS: dict[int, list[str]] = {
    1: [
        '🏆 Target the highest level Shattered Skulls you can beat. Points scale with level, from 6,000 (Lv.1-5) to 14,400 (Lv.36-40).',
        '└ Hitting one Shattered Skull with multiple troops counts as one hit per troop.',
        '🏆 Every kill drops a Prelude Supply Box.',
        '🏆 Save your action points and Shattered Skull attack items for today.',
    ],
    2: [
        '🏆 Always train your highest available bender tier to maximise points! Tier 7 gives 400 points, Tier 1 only 20.',
        '└ Upgrading benders to a higher tier can be done in larger batches, which is more time and cost effective.',
        '└ However, if you can only finish one batch, a new one gives more points!',
        '🏆 Start training benders before the day begins so you can collect them as soon as it starts.',
    ],
    3: [
        "🏆 Target the highest available level Fortress for maximum points, up to 96,000 for Level 8.",
        '└ Coordinate rally times with your alliance members to take down Fortresses effectively.',
        '🏆 Every Fortress drops a Prelude Reserve Box.',
        '🏆 Save your action points and rally items for today.',
    ],
    4: [
        '🏆 Start 2 builds ahead of time so they finish right when this day starts.',
        '└ Pay 100 gems to open the second construction queue if you don\'t have the construction bundle.',
        '└ Best upgrades: Town Hall, walls, healing centres and refineries.',
        '└ Power from Construction only counts while you are online.',
        '🏆 Start research ahead of time so it finishes right when this day starts.',
        '└ Best research: level 4/5 on 5-level research, level 8/9/10 on 10-level research, and bender tier upgrades.',
        '🏆 Always train your highest available bender tier to maximise points!',
        '└ Upgrading benders to a higher tier can be done in larger batches, which is more time and cost effective.',
        '└ However, if you can only finish one batch, a new one gives more points!',
        '🏆 Start training benders before the day begins so you can collect them as soon as it starts.',
        '🏆 Always save your companion upgrades for a power-up event!',
    ],
}

# Valor achievement levels (all 20 in the game): (War Points needed, Honor Points, Anima Crystals, 1h Speedups, Lv.5
# Custom Resource Chests).
VALOR_ACHIEVEMENTS = [
    (1_000_000, 10, 20, 5, 5),
    (5_000_000, 15, 30, 5, 5),
    (10_000_000, 20, 40, 5, 5),
    (20_000_000, 25, 50, 5, 5),
    (30_000_000, 30, 60, 5, 5),
    (40_000_000, 40, 70, 10, 10),
    (60_000_000, 50, 80, 10, 10),
    (80_000_000, 60, 90, 10, 10),
    (100_000_000, 70, 100, 10, 10),
    (150_000_000, 80, 120, 10, 10),
    (200_000_000, 100, 150, 15, 15),
    (300_000_000, 120, 200, 15, 15),
    (400_000_000, 140, 250, 15, 15),
    (600_000_000, 160, 300, 15, 15),
    (800_000_000, 180, 350, 15, 15),
    (1_000_000_000, 200, 400, 20, 20),
    (1_500_000_000, 250, 450, 20, 20),
    (2_000_000_000, 300, 500, 20, 20),
    (2_500_000_000, 350, 550, 20, 20),
    (3_000_000_000, 400, 600, 20, 20),
]


def _short_points(points: int) -> str:
    for size, suffix in ((1_000_000_000, 'B'), (1_000_000, 'M'), (1_000, 'K')):
        if points >= size:
            return f"{points / size:g}{suffix}"
    return str(points)


def _achievement_line(level: int, points: int, *rewards: tuple[str, int]) -> str:
    """One achievement level, compact on purpose: all 20 must fit one embed description or Discord shows gaps."""
    parts = " ".join(f"**{amount}** {_prelude_emoji(key)}".rstrip() for key, amount in rewards)
    return f"**Lv.{level}** {_short_points(points)} ➔ {parts}"


def _valor_line(level: int, points: int, honor: int, anima: int, speedups: int, chests: int) -> str:
    return _achievement_line(level, points, ('honor', honor), ('anima', anima), ('healing', speedups),
                             ('resource_chest', chests))


# Devotion achievement levels (all 20): (Lightstones donated, Honor Points, Gear Material Custom Chests, 1h Speedups,
# Lv.5 Custom Resource Chests).
DEVOTION_ACHIEVEMENTS = [
    (10_000, 5, 5, 5, 5),
    (50_000, 10, 5, 5, 5),
    (100_000, 15, 10, 5, 5),
    (200_000, 20, 10, 5, 5),
    (300_000, 25, 15, 5, 5),
    (400_000, 30, 15, 10, 10),
    (500_000, 35, 20, 10, 10),
    (600_000, 40, 20, 10, 10),
    (800_000, 45, 25, 10, 10),
    (1_000_000, 50, 25, 10, 10),
    (1_200_000, 55, 30, 15, 15),
    (1_500_000, 60, 30, 15, 15),
    (2_000_000, 70, 35, 15, 15),
    (2_500_000, 80, 35, 15, 15),
    (3_000_000, 90, 40, 15, 15),
    (4_000_000, 100, 40, 20, 20),
    (5_000_000, 120, 45, 20, 20),
    (7_000_000, 140, 45, 20, 20),
    (9_000_000, 160, 50, 20, 20),
    (12_000_000, 200, 50, 20, 20),
]


def _devotion_line(level: int, points: int, honor: int, gear: int, speedups: int, chests: int) -> str:
    return _achievement_line(level, points, ('honor', honor), ('gear_chest', gear), ('healing', speedups),
                             ('resource_chest', chests))


# Mastery achievement levels (all 20): (Lightcore Researches completed, Honor Points, Companion Material Custom Chests,
# 1h Speedups, Lv.5 Custom Resource Chests).
MASTERY_ACHIEVEMENTS = [
    (5, 5, 5, 5, 5),
    (10, 10, 10, 5, 5),
    (30, 15, 15, 5, 5),
    (50, 20, 20, 5, 5),
    (70, 25, 25, 5, 5),
    (90, 30, 30, 10, 10),
    (100, 35, 35, 10, 10),
    (110, 40, 40, 10, 10),
    (120, 45, 45, 10, 10),
    (130, 50, 50, 10, 10),
    (140, 55, 55, 15, 15),
    (150, 60, 60, 15, 15),
    (160, 70, 65, 15, 15),
    (180, 80, 70, 15, 15),
    (200, 90, 75, 15, 15),
    (220, 100, 80, 20, 20),
    (240, 120, 85, 20, 20),
    (260, 140, 90, 20, 20),
    (280, 160, 95, 20, 20),
    (300, 200, 100, 20, 20),
]


# Valor ranking rewards: (rank, Honor Points, Anima Crystals, 1h Speedups, Lv.6 Custom Resource Chests).
VALOR_RANKING = [
    ('1', 2_500, 4_000, 200, 50),
    ('2', 2_000, 3_000, 150, 45),
    ('3', 1_500, 2_000, 100, 40),
    ('4-5', 1_000, 1_500, 80, 35),
    ('6-10', 500, 1_000, 60, 30),
    ('11-15', 400, 800, 50, 25),
    ('16-20', 300, 600, 40, 20),
    ('21-25', 200, 500, 30, 10),
    ('26-50', 100, 400, 20, 5),
    ('51-100', 50, 300, 10, 3),
    ('101-200', 20, 200, 5, 2),
]


def _valor_ranking_line(rank: str, honor: int, anima: int, speedups: int, chests: int) -> str:
    return (
        f"• **{rank}** ➔ **{honor:,}x** {_prelude_emoji('honor')}Honor Points, "
        f"**{anima:,}x** {_prelude_emoji('anima')}Anima Crystal, **{speedups}x** {_prelude_emoji('healing')}1h Speedup, "
        f"**{chests}x** Lv.6 Custom Resource Chest"
    )


# Devotion ranking rewards: (rank, Honor Points, Gear Material Custom Chests, 1h Speedups, Lv.6 Custom Resource Chests).
DEVOTION_RANKING = [
    ('1', 2_500, 400, 200, 50),
    ('2', 2_000, 300, 150, 45),
    ('3', 1_500, 200, 100, 40),
    ('4-5', 1_000, 150, 80, 35),
    ('6-10', 500, 100, 60, 30),
    ('11-15', 400, 80, 50, 25),
    ('16-20', 300, 60, 40, 20),
    ('21-25', 200, 50, 30, 10),
    ('26-50', 100, 40, 20, 5),
    ('51-100', 50, 30, 10, 3),
    ('101-200', 20, 20, 5, 2),
]


def _devotion_ranking_line(rank: str, honor: int, gear: int, speedups: int, chests: int) -> str:
    return (
        f"• **{rank}** ➔ **{honor:,}x** {_prelude_emoji('honor')}Honor Points, "
        f"**{gear:,}x** {_prelude_emoji('gear_chest')}Gear Material Custom Chest, "
        f"**{speedups}x** {_prelude_emoji('healing')}1h Speedup, **{chests}x** Lv.6 Custom Resource Chest"
    )


# Mastery ranking rewards: (rank, Honor Points, Companion Material Custom Chests, 1h Speedups, Lv.6 Custom Resource Chests).
MASTERY_RANKING = [
    ('1', 2_500, 700, 200, 50),
    ('2', 2_000, 500, 150, 45),
    ('3', 1_500, 400, 100, 40),
    ('4-5', 1_000, 300, 80, 35),
    ('6-10', 500, 200, 60, 30),
    ('11-15', 400, 100, 50, 25),
    ('16-20', 300, 80, 40, 20),
    ('21-25', 200, 60, 30, 10),
    ('26-50', 100, 50, 20, 5),
    ('51-100', 50, 30, 10, 3),
    ('101-200', 20, 20, 5, 2),
]


def _mastery_ranking_line(rank: str, honor: int, companion: int, speedups: int, chests: int) -> str:
    return (
        f"• **{rank}** ➔ **{honor:,}x** {_prelude_emoji('honor')}Honor Points, "
        f"**{companion:,}x** {_prelude_emoji('companion_chest')}Companion Material Custom Chest, "
        f"**{speedups}x** {_prelude_emoji('healing')}1h Speedup, **{chests}x** Lv.6 Custom Resource Chest"
    )


# Abyss Chronicles: 13 chapters, one mission each: (chapter start in UTC, Alliance or World mission, mission, Honor
# Points, Darkstone, 5m Healing Speedups, Lv.5 Custom Resource Chests). A chapter ends when the next one starts (the last
# one at ABYSS_CHAPTERS_END); rewards are claimable at the chapter's end.
ABYSS_CHAPTERS_END = '2026-10-27 00:00'
ABYSS_CHAPTERS = [
    ('2026-10-14 00:00', 'Alliance', 'Capture 1 Lv.1 Post', 10, 2_000, 5, 5),
    ('2026-10-14 22:00', 'Alliance', 'Capture 1 Bastion', 10, 3_000, 5, 5),
    ('2026-10-15 22:00', 'Alliance', 'Capture 1 Plagued Great Tree', 20, 3_000, 5, 5),
    ('2026-10-16 22:00', 'Alliance', 'Capture 1 Temple', 20, 3_000, 5, 5),
    ('2026-10-17 22:00', 'Alliance', 'Capture 1 Oracle', 50, 6_000, 10, 10),
    ('2026-10-18 22:00', 'World', 'Capture 1 Grand Bazaar', 80, 10_000, 20, 20),
    ('2026-10-19 22:00', 'Alliance', 'Capture 1 Lv.2 Pass', 10, 3_000, 5, 5),
    ('2026-10-20 22:00', 'Alliance', 'Capture 1 Restorative Site', 10, 3_000, 5, 5),
    ('2026-10-21 22:00', 'Alliance', 'Capture 1 Corrupted Great Tree', 20, 3_000, 5, 5),
    ('2026-10-22 22:00', 'Alliance', 'Capture 1 Pantheon', 20, 3_000, 5, 5),
    ('2026-10-23 22:00', 'Alliance', 'Capture 1 Lv.3 Pass', 60, 10_000, 20, 20),
    ('2026-10-24 22:00', 'Alliance', 'Capture 1 Lv.4 Pass', 60, 5_000, 20, 20),
    ('2026-10-25 22:00', 'World', 'Capture the Ziggurat of Corruption', 100, 20_000, 30, 30),
]


def _utc_timestamp(when: str) -> int:
    from datetime import datetime, timezone
    return int(datetime.strptime(when, '%Y-%m-%d %H:%M').replace(tzinfo=timezone.utc).timestamp())


def _chapter_line(number: int, start: str, scope: str, mission: str, honor: int, darkstone: int,
                  speedups: int, chests: int) -> str:
    when = f"starts <t:{_utc_timestamp(start)}:f>"
    if number == len(ABYSS_CHAPTERS):
        when += f", ends <t:{_utc_timestamp(ABYSS_CHAPTERS_END)}:f>"
    rewards = " ".join(f"**{n:,}** {_prelude_emoji(k)}".rstrip() for k, n in (
        ('honor', honor), ('darkstone', darkstone), ('healing', speedups), ('resource_chest', chests)))
    return f"• **Ch.{number}** {mission} ({scope}, {when})\n└ {rewards}"


# Domination missions: (Alliance or World mission, task, Honor Points, Legendary Spirit Shard or Badge, how many of it,
# 1h Speedups, Lv.5 Custom Resource Chests, required achievement levels).
DOMINATION_MISSIONS = [
    ('Alliance', 'Capture 10 Territories', 20, 'spirit_shard', 5, 5, 5, 'Lv.1 Valor'),
    ('Alliance', 'Capture 30 Territories', 40, 'spirit_badge', 5, 5, 5, 'Lv.3 Valor'),
    ('Alliance', 'Capture 50 Territories', 60, 'spirit_shard', 10, 10, 10, 'Lv.5 Valor, Lv.5 Devotion'),
    ('Alliance', 'Capture 1 Bastion', 40, 'spirit_badge', 10, 10, 10, 'Lv.7 Valor, Lv.7 Mastery'),
    ('Alliance', 'Capture 2 Great Trees', 40, 'spirit_shard', 10, 10, 10, 'Lv.10 Valor, Lv.10 Devotion'),
    ('Alliance', 'Capture 2 Temples', 40, 'spirit_badge', 10, 10, 10, 'Lv.12 Valor'),
    ('World', 'Capture 4 Lv.1 Passes', 60, 'spirit_shard', 10, 10, 10, 'Lv.14 Valor, Lv.8 Mastery'),
    ('Alliance', 'Capture 2 Oracles', 60, 'spirit_badge', 10, 10, 10, 'Lv.10 Valor, Lv.10 Devotion'),
    ('Alliance', 'Capture 1 Grand Bazaar', 60, 'spirit_shard', 15, 15, 15, 'Lv.10 Valor, Lv.10 Mastery'),
    ('World', 'Capture 2 Grand Bazaars', 100, 'spirit_badge', 15, 15, 15, 'Lv.12 Valor'),
    ('World', 'Capture 4 Lv.2 Passes', 60, 'spirit_shard', 15, 15, 15, 'Lv.16 Valor'),
    ('World', 'Capture 4 Lv.3 Passes', 60, 'spirit_badge', 15, 15, 15, 'Lv.12 Valor'),
    ('Alliance', 'Capture 3 Pantheons', 60, 'spirit_shard', 15, 15, 15, 'Lv.14 Valor, Lv.8 Mastery'),
    ('World', 'Capture 6 Lv.4 Passes', 60, 'spirit_badge', 15, 15, 15, 'Lv.16 Valor'),
    ('World', 'Capture the Ziggurat of Corruption', 150, 'spirit_shard', 20, 20, 20, 'Lv.10 Valor, Lv.10 Devotion'),
]


def _domination_line(scope: str, task: str, honor: int, item: str, amount: int, speedups: int, chests: int,
                     requirements: str) -> str:
    rewards = " ".join(f"**{n}** {_prelude_emoji(k)}".rstrip() for k, n in (
        ('honor', honor), (item, amount), ('healing', speedups), ('resource_chest', chests)))
    return f"• **{task}** ({scope})\n└ {rewards} ┃ Needs {requirements}"


def _mastery_line(level: int, points: int, honor: int, companion: int, speedups: int, chests: int) -> str:
    return _achievement_line(level, points, ('honor', honor), ('companion_chest', companion), ('healing', speedups),
                             ('resource_chest', chests))


# The Prelude is a phase of Glowworm's Ruse, not a separate event: its daily missions, rewards and guide live in the
# Ruse entry (tasks[i] is Prelude mission day i+1, see events/reminders.py STAGE_EVENTS).
# Extra /eventinfo sections for the SvS entry (the overview would be too long). key -> select value "page:<key>".
SVS_PAGES = [
    {
        'key': 'abyss',
        'label': '🌀 Land of the Abyss',
        'title': 'Land of the Abyss',
        'lines': [
            '**Timeline** (14 days)',
            '• **Days 1~4:** gather at your Start Areas. Collect and refine Darkstone and defeat the Gnawed Skulls to capture key Strongholds.',
            '• **Days 5~6:** the Lv.1 Pass opens a new Area with the Grand Bazaar at its center. Alliances compete against other Worlds for First Capture Rewards and territories.',
            '• **Days 7~10:** a new Area opens with the Lv.2 Pass and stays a Safe Area until the Lv.3 Pass opens. Beat stronger Gnawed Skulls and capture Strongholds.',
            '• **Days 11~14:** the Lv.3 and Lv.4 Passes open in turn and the Ziggurat of Corruption, held by Awakened Father Glowworm, becomes accessible. The World and Alliance with the final capture claim ultimate glory.',
            'For 3 days after it opens, **Faded Light** lets you exchange leftover Spirit Shards for Spirit Tokens.',
            '',
            '**Entry & Return**',
            '• Leaders with Town Hall Lv.20+ can relocate their City to the Land of the Abyss once it opens.',
            '• Your City leaves the World and lands randomly in your Start Area.',
            '• You can enter or return at any time. Returning costs 1 Random City Relocation and puts your City on the outskirts of the World.',
            '• Bender Redemption: 25% to 50% of the Benders retired in the Land of the Abyss return to your City after it closes (at least 25% automatically, up to 50% with the Abyssal Pass).',
            '',
            '**Layout**',
            '• 13 Areas, with the 4 Worlds starting in the Start Areas at the corners.',
            '• The Start Area is a Safe Area, and Passes connected to it cannot be captured by Alliances from other Worlds.',
            '• Resource sites go up to Lv.11, and Darkstone Veins occasionally appear for gathering Darkstone.',
            '• Gnawed Skulls (a special Shattered Skull) and Gnawed Skulls\' Fortresses appear.',
        ],
    },
    {
        'key': 'strongholds',
        'label': '🏰 Strongholds & Invasion',
        'title': 'Strongholds & Invasion',
        'lines': [
            '**Territory Expansion**',
            '• Alliance Fortress II can only be built in the Start Area (a second one can be built there too). After that, capture Strongholds to expand your territory.',
            '• Restoring a Stronghold needs Alliance Lightstones, and more the more Strongholds you hold. Members donate them.',
            '• First Capture Rewards are granted once a Stronghold is restored.',
            '',
            '**Ally**',
            '• Alliances from your World show as Allies with similar territory colors, but you can still attack them at any time.',
            '',
            '**Special Strongholds**',
            '• **Plagued / Corrupted Great Tree:** once captured and restored, officers can search for 10 Crab Spiders every 12 hours. Defeat them with a rally; every Leader who joins gets a Bounty Chest.',
            '• **Grand Bazaar:** once captured and restored, all Leaders in the World can buy from it (Rua and Tuya\'s Bazaar). Items refresh daily at 00:00 and 12:00 UTC. There are two types of Bazaar with different items.',
            '',
            '**Alliance Invasion**',
            '• Build a Front Line II in the Land of the Abyss. An Invasion started or scheduled by an officer whose City is in the Abyss takes place there.',
            '• It summons a powerful Giant Goat Gorilla and gives better rewards.',
            '• Only one Alliance Invasion every 48 hours, wherever it is held.',
        ],
    },
    {
        'key': 'darkstone',
        'label': '💎 Darkstone',
        'title': 'Darkstone',
        'lines': [
            '1. Darkstone can only be mined in the Land of the Abyss (from Darkstone Veins that occasionally appear) and vanishes if it leaves. Refine it at the Darkstone Refinery into Lightstone (50%) or Lightcore (50%).',
            '2. Lightcores fuel Lightcore Research; Lightstones power alliance Lightstone Research and restoring Strongholds.',
            '3. The Refinery stays usable in your original World while the event is open. It, the research and all Darkstone, Lightstone and Lightcore disappear when the event ends.',
        ],
    },
    {
        'key': 'achievements',
        'label': '🏅 Achievements & Rankings',
        'title': 'Achievements & Rankings',
        'lines': [
            '4 Achievements unlock when the Land of the Abyss opens, with rewards (incl. Honor Points) by completion level:',
            '1. **Valor**: War Points, only from battles against other Worlds.',
            '2. **Devotion**: Lightstone Donation.',
            '3. **Mastery**: Lightcore Research.',
            '4. **Domination**: an Alliance or World captures Strongholds. Decided when the Abyss Chronicles end; claimable for 71 hours after the event and depends on your alliance when it ends.',
            '',
            'Valor, Devotion and Mastery also pay out by final ranking when the Abyss Chronicles end. Minimum points to qualify: Valor 10,000,000, Devotion 200,000, Mastery 50.',
            '',
            '**Ultimate Victory**',
            'When the Abyss Chronicles end, the Alliance and World that capture the final Stronghold, the Ziggurat of Corruption, claim the glory.',
            '',
            '**Honor Shop**',
            'Honor Points come from Abyss Chronicles, Achievements, Rankings and more, and buy items in the Honor Shop. New items will keep being added.',
            '',
            'Valor, Devotion and Mastery achievements are in the Tasks tab (the War Points rules are on the Valor page). '
            'The Domination missions are in the Tasks tab too, and the chapter missions on the Abyss Chronicles page. The Valor, Devotion and Mastery ranking rewards are in the Rewards tab.',
        ],
    },
    {
        'key': 'chronicles',
        'label': '📜 Abyss Chronicles',
        'title': 'Abyss Chronicles',
        'lines': [
            'When the Land of the Abyss opens, the Abyss Chronicles begin and run through 13 chapters. Other events (such '
            'as Darkness to Light) also start according to the Chronicles.',
            '',
            'When an Alliance or World achieves a chapter objective by the end of the chapter, its Leaders can claim '
            'the rewards, but only Leaders who joined that Alliance or World before the chapter ends.',
            '',
            'One chapter mission each. The mission must be captured and restored by the chapter end, and the rewards '
            '(Honor, Darkstone, 5m Healing Speedups, Lv.5 Resource Chests) are claimable at the chapter end. Chapter 1 '
            'starts when the Abyss opens (00:00 UTC), the rest at 22:00 UTC.',
            '',
            *[_chapter_line(n, *row) for n, row in enumerate(ABYSS_CHAPTERS, start=1)],
        ],
    },
    {
        'key': 'valor',
        'label': '⚔️ Valor',
        'title': 'Valor',
        'lines': [
            'War Points come from battles against troops of Leaders from other Worlds in the Land of the Abyss (not from '
            'attacking Leaders of your own World).',
            '',
            '**Enemy benders wounded/retired by you (per bender)**',
            '• Tier 1: 2, Tier 2: 4, Tier 3: 12, Tier 4: 32, Tier 5: 80, Tier 6: 200, Tier 7: 492',
            '',
            '**Your benders wounded/retired (per bender)**',
            '• Tier 1: 1, Tier 2: 2, Tier 3: 6, Tier 4: 16, Tier 5: 40, Tier 6: 100, Tier 7: 246',
            '',
            'Valor achievement rewards are in the Tasks tab and the ranking rewards in the Rewards tab.',
        ],
    },
]

# Darkness to Light: the Land of the Abyss' opening event (its first 2 days). Cumulative Darkstone-refining tiers plus an
# individual ranking.
# Task tiers: (Darkstone to refine, Darkstone reward, AP Potion 200s, special item key, 5m Healing Speedups, Lv.5 resource
# chests). The chest count of the first three tiers isn't readable in the screenshots and is assumed to be 1.
DARKNESS_SPECIAL_ITEMS = {
    'golden_scroll': ('Golden Scroll', 'GoldenParchment:1552241998931427349'),
    'mystic_ore': ('Mystic Ore', 'mysticalore:1552242019248640043'),
    'random_relocation': ('Random City Relocation', 'RandomTeleportation:1552957727125405766'),
    'city_relocation': ('City Relocation', 'TerritorialTeleportation:1552248325250613292'),
}
DARKNESS_TASKS = [
    (1_000, 500, 1, 'golden_scroll', 5, 1),
    (5_000, 1_000, 1, 'mystic_ore', 10, 1),
    (10_000, 1_500, 1, 'random_relocation', 20, 1),
    (20_000, 2_000, 1, 'golden_scroll', 30, 2),
    (40_000, 2_500, 2, 'mystic_ore', 40, 3),
    (60_000, 3_000, 3, 'random_relocation', 50, 4),
    (80_000, 3_500, 4, 'random_relocation', 60, 6),
    (100_000, 4_000, 5, 'city_relocation', 70, 10),
]

# Ranking: (rank, Anima Crystals, 60m Speedups, count of each of 500K Food, Wood, Stone and 250K Gold).
DARKNESS_RANKING = [
    ('1', 500, 50, 50),
    ('2', 400, 40, 40),
    ('3', 300, 30, 30),
    ('4-5', 200, 25, 25),
    ('6-10', 150, 20, 20),
    ('11-15', 100, 15, 15),
    ('16-20', 80, 10, 10),
    ('21-25', 60, 5, 8),
    ('26-50', 40, 3, 6),
    ('51-100', 30, 2, 4),
    ('101-200', 20, 1, 2),
]


def _darkness_task_line(target: int, darkstone: int, potions: int, special: str, healing: int, chests: int) -> str:
    label, emoji = DARKNESS_SPECIAL_ITEMS[special]
    return (
        f"• **Refine {target:,} Darkstone**\n└ **{darkstone:,}x** <:darkstone:1559841684932788355> Darkstone, "
        f"**{potions}x** <:potion:1552249662960836678> AP Potion 200, **1x** <:{emoji}> {label}, "
        f"**{healing}x** {_prelude_emoji('healing')}Healing Speedup 5m, "
        f"**{chests}x** {_prelude_emoji('resource_chest')}Lv.5 Custom Resource Chest"
    )


def _darkness_ranking_line(rank: str, anima: int, speedups: int, resources: int) -> str:
    return (
        f"• **{rank}** ➔ **{anima:,}x** {_prelude_emoji('anima')}Anima Crystal, "
        f"**{speedups}x** {_prelude_emoji('healing')}Speedup 60m, "
        f"**{resources}x** each of {_prelude_emoji('food')}500K Food, {_prelude_emoji('wood')}500K Wood, "
        f"{_prelude_emoji('stone')}500K Stone and {_prelude_emoji('gold')}250K Gold"
    )


# Bender Call to Arms: runs on days 3 and 4 of the Land of the Abyss, same shape as
# Darkness to Light but counting Tier 4 or higher benders recruited. Task tiers: (benders recruited, Darkstone reward,
# AP Potion 200s, special item label, its emoji (None for a plain label), 5m Healing Speedups, Lv.5 resource chests).
BENDER_CALL_DAYS = 2
BENDER_CALL_OFFSET_DAYS = 2  # days after the Land of the Abyss opens
BENDER_CALL_RETURN_OFFSET_DAYS = 8  # it returns on 22-23 Oct
BENDER_CALL_MIN_POINTS = 500_000
BENDER_CALL_TASKS = [
    (2_000, 500, 1, 'Golden Scroll', 'GoldenParchment:1552241998931427349', 5, 1),
    (5_000, 1_000, 1, 'Mystic Ore', 'mysticalore:1552242019248640043', 10, 1),
    (10_000, 1_500, 1, 'Random City Relocation', 'RandomTeleportation:1552957727125405766', 20, 1),
    (15_000, 2_000, 1, 'Golden Scroll', 'GoldenParchment:1552241998931427349', 30, 2),
    (20_000, 2_500, 2, 'Mystic Ore', 'mysticalore:1552242019248640043', 40, 3),
    (30_000, 3_000, 3, 'Random City Relocation', 'RandomTeleportation:1552957727125405766', 50, 4),
    (40_000, 3_500, 4, 'Territorial City Relocation', 'TerritorialTeleportation:1552248325250613292', 60, 6),
    (50_000, 4_000, 5, 'City Relocation', 'TerritorialTeleportation:1552248325250613292', 70, 10),
]

# Ranking: (rank, Gear Material Custom Chests, 60m Speedups, count of each of 500K Food, Wood, Stone and 250K Gold).
BENDER_CALL_RANKING = [
    ('1', 100, 50, 50),
    ('2', 80, 40, 40),
    ('3', 60, 30, 30),
    ('4-5', 50, 25, 25),
    ('6-10', 40, 20, 20),
    ('11-15', 30, 15, 15),
    ('16-20', 20, 10, 10),
    ('21-25', 10, 5, 8),
    ('26-50', 5, 3, 6),
    ('51-100', 3, 2, 4),
    ('101-200', 2, 1, 2),
]


# Throne of the G.O.A.T.: damage dealt to the Giant Goat Gorilla in the Land of the Abyss' invasions. It runs alongside
# Bender Call to Arms (days 3-4) and returns on days 8-9. Task tiers: (damage, Darkstone reward, AP Potion 200s, 5m
# Healing Speedups, Lv.5 resource chests).
GOAT_DAYS = 2
GOAT_RETURN_OFFSET_DAYS = 7  # days after the Land of the Abyss opens
GOAT_MIN_POINTS = 5_000_000
GOAT_TASKS = [
    (1_000_000, 500, 1, 10, 1),
    (5_000_000, 1_000, 1, 20, 2),
    (20_000_000, 1_500, 2, 30, 3),
    (50_000_000, 2_000, 3, 50, 5),
]

# Ranking: (rank, Gems, 60m Speedups, count of each of 500K Food, Wood, Stone and 250K Gold).
GOAT_RANKING = [
    ('1', 2_000, 50, 50),
    ('2', 1_500, 40, 40),
    ('3', 1_000, 30, 30),
    ('4-5', 800, 25, 25),
    ('6-10', 600, 20, 20),
    ('11-15', 500, 15, 15),
    ('16-20', 400, 10, 10),
    ('21-25', 300, 5, 8),
    ('26-50', 200, 3, 6),
    ('51-100', 100, 2, 4),
    ('101-200', 50, 1, 2),
]


def _goat_task_line(damage: int, darkstone: int, potions: int, healing: int, chests: int) -> str:
    return (
        f"• **Deal {damage:,} damage in the Land of the Abyss' invasions**\n└ **{darkstone:,}x** "
        f"{_prelude_emoji('darkstone')}Darkstone, **{potions}x** <:potion:1552249662960836678> AP Potion 200, "
        f"**{healing}x** {_prelude_emoji('healing')}Healing Speedup 5m, "
        f"**{chests}x** {_prelude_emoji('resource_chest')}Lv.5 Custom Resource Chest"
    )


def _goat_ranking_line(rank: str, gems: int, speedups: int, resources: int) -> str:
    return (
        f"• **{rank}** ➔ **{gems:,}x** {_prelude_emoji('gem')}Gem, **{speedups}x** {_prelude_emoji('healing')}Speedup 60m, "
        f"**{resources}x** each of {_prelude_emoji('food')}500K Food, {_prelude_emoji('wood')}500K Wood, "
        f"{_prelude_emoji('stone')}500K Stone and {_prelude_emoji('gold')}250K Gold"
    )


# Master of the Battlefield: War Points earned against other Worlds in the Land of the Abyss (the Valor rules). Runs on
# days 5 and 6 of the Land of the Abyss. Task tiers: (War Points, Darkstone reward, Anima Crystals, 5m Healing
# Speedups, Lv.5 resource chests). Its ranking rewards are the same as Darkness to Light's (DARKNESS_RANKING).
MASTER_BATTLEFIELD_DAYS = 2
MASTER_BATTLEFIELD_OFFSET_DAYS = 4  # days after the Land of the Abyss opens
MASTER_BATTLEFIELD_MIN_POINTS = 5_000_000
MASTER_BATTLEFIELD_TASKS = [
    (1_000_000, 1_000, 10, 10, 2),
    (5_000_000, 2_000, 15, 20, 5),
    (10_000_000, 3_000, 20, 30, 10),
    (20_000_000, 4_000, 25, 40, 15),
    (35_000_000, 5_000, 30, 50, 20),
    (50_000_000, 8_000, 35, 60, 25),
    (75_000_000, 10_000, 40, 80, 30),
    (100_000_000, 20_000, 50, 100, 40),
]


def _master_task_line(points: int, darkstone: int, anima: int, healing: int, chests: int) -> str:
    return (
        f"• **Acquire {points:,} War Points**\n└ **{darkstone:,}x** {_prelude_emoji('darkstone')}Darkstone, "
        f"**{anima}x** {_prelude_emoji('anima')}Anima Crystal, "
        f"**{healing}x** {_prelude_emoji('healing')}Healing Speedup 5m, "
        f"**{chests}x** {_prelude_emoji('resource_chest')}Lv.5 Custom Resource Chest"
    )


# World Mobilization: resources and speedups used in the Land of the Abyss, running alongside Master of the Battlefield.
# Tasks: (what to use, target, Darkstone reward, AP Potion 200s, 5m Healing Speedups, Lv.5 resource chests).
WORLD_MOBILIZATION_MIN_POINTS = 300_000
WORLD_MOBILIZATION_TASKS = [
    ('Use Food', '30,000,000', 2_500, 2, 30, 3),
    ('Use Wood', '30,000,000', 2_500, 2, 30, 3),
    ('Use Stone', '30,000,000', 2_500, 2, 30, 3),
    ('Use Gold', '20,000,000', 3_000, 2, 50, 5),
    ('Use Speedup 1,000m', '1,000', 1_000, 1, 10, 1),
    ('Use Speedup 3,000m', '3,000', 1_500, 1, 20, 2),
    ('Use Speedup 6,000m', '6,000', 2_000, 1, 30, 3),
    ('Use Speedup 10,000m', '10,000', 3_000, 2, 40, 4),
    ('Use Speedup 15,000m', '15,000', 4_000, 3, 50, 5),
]

# Ranking: (rank, Chests, 60m Speedups, count of each of 500K Food, Wood, Stone and 250K Gold). The chest's name isn't
# known yet (a brown chest with a spiral).
WORLD_MOBILIZATION_RANKING = [
    ('1', 250, 50, 50),
    ('2', 200, 40, 40),
    ('3', 150, 30, 30),
    ('4-5', 120, 25, 25),
    ('6-10', 100, 20, 20),
    ('11-15', 80, 15, 15),
    ('16-20', 60, 10, 10),
    ('21-25', 50, 5, 8),
    ('26-50', 30, 3, 6),
    ('51-100', 20, 2, 4),
    ('101-200', 10, 1, 2),
]


def _world_mobilization_task_line(task: str, target: str, darkstone: int, potions: int, healing: int,
                                  chests: int) -> str:
    return (
        f"• **{task}** ({target})\n└ **{darkstone:,}x** {_prelude_emoji('darkstone')}Darkstone, "
        f"**{potions}x** <:potion:1552249662960836678> AP Potion 200, "
        f"**{healing}x** {_prelude_emoji('healing')}Healing Speedup 5m, "
        f"**{chests}x** {_prelude_emoji('resource_chest')}Lv.5 Custom Resource Chest"
    )


def _world_mobilization_ranking_line(rank: str, chests: int, speedups: int, resources: int) -> str:
    return (
        f"• **{rank}** ➔ **{chests}x** {_prelude_emoji('companion_chest')}Companion Material Custom Chest, "
        f"**{speedups}x** {_prelude_emoji('healing')}Speedup 60m, "
        f"**{resources}x** each of {_prelude_emoji('food')}500K Food, {_prelude_emoji('wood')}500K Wood, "
        f"{_prelude_emoji('stone')}500K Stone and {_prelude_emoji('gold')}250K Gold"
    )


def _bender_call_task_line(target: int, darkstone: int, potions: int, special: str, emoji: str | None,
                           healing: int, chests: int) -> str:
    icon = f'<:{emoji}> ' if emoji else ''
    return (
        f"• **Recruit {target:,} Tier 4 or higher Benders**\n└ **{darkstone:,}x** <:darkstone:1559841684932788355> "
        f"Darkstone, **{potions}x** <:potion:1552249662960836678> AP Potion 200, **1x** {icon}{special}, "
        f"**{healing}x** {_prelude_emoji('healing')}Healing Speedup 5m, "
        f"**{chests}x** {_prelude_emoji('resource_chest')}Lv.5 Custom Resource Chest"
    )


# Destruction Operation: runs on days 7 and 8 of the Land of the Abyss and counts Gnawed Skulls, Crab Spiders and Gnawed
# Skulls' Fortresses defeated. Tasks: (what to do, target, Darkstone reward, special item label, its emoji, 5m Healing
# Speedups, Lv.5 resource chests); only the first tiers are visible, Crab Spider may have more.
DESTRUCTION_DAYS = 2
DESTRUCTION_OFFSET_DAYS = 6  # days after the Land of the Abyss opens
DESTRUCTION_MIN_POINTS = 100_000
_SCROLL = 'GoldenParchment:1552241998931427349'
_ORE = 'mysticalore:1552242019248640043'
_RANDOM_RELOCATION = 'RandomTeleportation:1552957727125405766'
_TERRITORIAL_RELOCATION = 'TerritorialTeleportation:1552248325250613292'
DESTRUCTION_TASKS = [
    ('Defeat Gnawed Skulls', 10, 500, 'Golden Scroll', _SCROLL, 5, 1),
    ('Defeat Gnawed Skulls', 30, 1_000, 'Mystic Ore', _ORE, 10, 2),
    ('Defeat Gnawed Skulls', 50, 1_500, 'Random City Relocation', _RANDOM_RELOCATION, 20, 3),
    ('Defeat Gnawed Skulls', 100, 2_000, 'Territorial City Relocation', _TERRITORIAL_RELOCATION, 30, 4),
    ("Destroy Lv.9 or higher Gnawed Skulls' Fortress", 5, 500, 'Golden Scroll', _SCROLL, 5, 1),
    ("Destroy Lv.9 or higher Gnawed Skulls' Fortress", 10, 1_000, 'Mystic Ore', _ORE, 10, 2),
    ("Destroy Lv.9 or higher Gnawed Skulls' Fortress", 20, 1_500, 'Random City Relocation', _RANDOM_RELOCATION, 20, 3),
    ("Destroy Lv.9 or higher Gnawed Skulls' Fortress", 30, 2_000, 'Territorial City Relocation',
     _TERRITORIAL_RELOCATION, 30, 4),
    ('Defeat Crab Spider', 5, 3_000, 'Territorial City Relocation', _TERRITORIAL_RELOCATION, 50, 5),
]


def _destruction_task_line(task: str, target: int, darkstone: int, special: str, emoji: str, healing: int,
                           chests: int) -> str:
    return (
        f"• **{task}** ({target:,})\n└ **{darkstone:,}x** {_prelude_emoji('darkstone')}Darkstone, "
        f"**1x** <:{emoji}> {special}, **{healing}x** {_prelude_emoji('healing')}Healing Speedup 5m, "
        f"**{chests}x** {_prelude_emoji('resource_chest')}Lv.5 Custom Resource Chest"
    )


def _bender_call_ranking_line(rank: str, chests: int, speedups: int, resources: int) -> str:
    return (
        f"• **{rank}** ➔ **{chests}x** {_prelude_emoji('gear_chest')}Gear Material Custom Chest, **{speedups}x** {_prelude_emoji('healing')}Speedup 60m, "
        f"**{resources}x** each of {_prelude_emoji('food')}500K Food, {_prelude_emoji('wood')}500K Wood, "
        f"{_prelude_emoji('stone')}500K Stone and {_prelude_emoji('gold')}250K Gold"
    )


# All-Out War: the last event in the Glowworm's Ruse menu. Tasks: (what to do, target, Anima Crystals, AP Potion 200s,
# 5m Healing Speedups, Lv.5 resource chests).
ALL_OUT_WAR_DAYS = 2
ALL_OUT_WAR_OFFSET_DAYS = 12  # days after the Land of the Abyss opens: its last 2 days
ALL_OUT_WAR_MIN_POINTS = 1_000_000
ALL_OUT_WAR_TASKS = [
    ("Acquire War Points in Glowworm's Ruse", 10_000_000, 20, 1, 20, 10),
    ("Acquire War Points in Glowworm's Ruse", 50_000_000, 50, 3, 50, 20),
    ('Defeat Gnawed Skulls', 30, 10, 1, 10, 5),
    ("Destroy Lv.9 or higher Gnawed Skulls' Fortress", 10, 10, 1, 10, 5),
    ('Recruit Tier 4 or Higher Benders', 30_000, 10, 1, 10, 5),
    ('Use Speedup (minutes)', 10_000, 10, 1, 10, 5),
]

# Ranking: (rank, Gear Material Custom Chests, 60m Speedups, count of each of 500K Food, Wood, Stone and 250K Gold).
ALL_OUT_WAR_RANKING = [
    ('1', 200, 100, 50),
    ('2', 150, 80, 40),
    ('3', 100, 60, 30),
    ('4-5', 80, 50, 25),
    ('6-10', 60, 40, 20),
    ('11-15', 50, 30, 15),
    ('16-20', 40, 20, 10),
    ('21-25', 30, 10, 8),
    ('26-50', 20, 5, 6),
    ('51-100', 10, 3, 4),
    ('101-200', 5, 2, 2),
]


def _all_out_war_task_line(task: str, target: int, anima: int, potions: int, healing: int, chests: int) -> str:
    return (
        f"• **{task}** ({target:,})\n└ **{anima}x** {_prelude_emoji('anima')}Anima Crystal, "
        f"**{potions}x** <:potion:1552249662960836678> AP Potion 200, "
        f"**{healing}x** {_prelude_emoji('healing')}Healing Speedup 5m, "
        f"**{chests}x** {_prelude_emoji('resource_chest')}Lv.5 Custom Resource Chest"
    )


def _all_out_war_ranking_line(rank: str, chests: int, speedups: int, resources: int) -> str:
    return (
        f"• **{rank}** ➔ **{chests}x** {_prelude_emoji('gear_chest')}Gear Material Custom Chest, "
        f"**{speedups}x** {_prelude_emoji('healing')}Speedup 60m, "
        f"**{resources}x** each of {_prelude_emoji('food')}500K Food, {_prelude_emoji('wood')}500K Wood, "
        f"{_prelude_emoji('stone')}500K Stone and {_prelude_emoji('gold')}250K Gold"
    )


# Daily Goals of the Land of the Abyss: (goal, target). Every goal gives the same reward: 10 SvS Daily Points,
# 200 Darkstone, 2 Healing Speedups 5m and 1 Lv.5 Custom Resource Chest. Chests at 30, 60 and 90 points (contents unknown).
DAILY_GOALS = [
    ('Recruit Tier 4 or Higher Benders', 10_000),
    ('Use Speedup (minutes)', 3_000),
    ('Construct the Darkstone Refinery', 1),
    ('Refine Darkstone', 5_000),
    ('Defeat Gnawed Skulls', 10),
    ("Destroy Lv.9 or higher Gnawed Skulls' Fortresses", 3),
    ('Complete Lightcore Research', 3),
    ('Donate Lightstones', 5_000),
    ('Complete Expeditions', 15),
    ('Gather Darkstone from the Darkstone Vein', 300),
    ('Gather Resources from the Field', 1_000_000),
]

# Darkness to Light, Daily Goals and the Darkness to Light ranking sit right after the Land of the Abyss page.
SVS_PAGES[1:1] = [
    {
        'key': 'darkness',
        'label': '🌑 Darkness to Light',
        'title': 'Darkness to Light',
        'lines': [
            "A 2-day event in the Glowworm's Ruse menu that always runs on the first 2 days of the Land of the Abyss.",
            '',
            '1. Claim rewards based on the number of Darkstones refined.',
            '2. Refine Darkstones during the event to earn Ranking Points.',
            '3. Rankings are determined by the Ranking Points accumulated during the event, and individual rewards can '
            'be claimed according to your rank.',
            '4. You must earn at least 5,000 points to receive ranking rewards!',
            '',
            '**Refine Darkstone** (cumulative tiers, each claimed once you have refined that much)',
            *[_darkness_task_line(*row) for row in DARKNESS_TASKS],
        ],
    },
    {
        'key': 'darkness_ranking',
        'label': '🌑 Darkness to Light Ranking',
        'title': 'Darkness to Light Ranking',
        'lines': [
            'Requires at least 5,000 points.',
            '',
            *[_darkness_ranking_line(*row) for row in DARKNESS_RANKING],
        ],
    },
    {
        'key': 'bender_call',
        'label': '🧑‍🤝‍🧑 Bender Call to Arms',
        'title': 'Bender Call to Arms',
        'lines': [
            'A 2-day event of the Land of the Abyss. '
            'Recruit powerful Benders to defend your City and prepare for battles!',
            '',
            '1. Claim rewards based on the number of Tier 4 or higher Benders recruited during the event.',
            '2. Earn Ranking Points by recruiting Tier 4 or higher Benders.',
            '3. Rankings are determined by the Ranking Points accumulated during the event, and individual rewards can '
            'be claimed according to your rank.',
            f'4. You must earn at least {BENDER_CALL_MIN_POINTS:,} points to receive ranking rewards!',
            '',
            '**Recruit Benders** (cumulative tiers, each claimed once you have recruited that many)',
            *[_bender_call_task_line(*row) for row in BENDER_CALL_TASKS],
        ],
    },
    {
        'key': 'bender_call_ranking',
        'label': '🧑‍🤝‍🧑 Bender Call Ranking',
        'title': 'Bender Call to Arms Ranking',
        'lines': [
            f'Requires at least {BENDER_CALL_MIN_POINTS:,} points.',
            '',
            *[_bender_call_ranking_line(*row) for row in BENDER_CALL_RANKING],
        ],
    },
    {
        'key': 'destruction',
        'label': '🔥 Destruction Operation',
        'title': 'Destruction Operation',
        'lines': [
            "A 2-day event that runs on days 7 and 8 of the Land of the Abyss. The Gnawed Skulls, seeking Glowworm's "
            'revival, grow ever more aggressive! Take up arms with your Alliance members, wipe them out to the last, '
            'and claim the ultimate glory!',
            '',
            "1. Claim rewards based on the number of Gnawed Skulls, Crab Spiders, and Gnawed Skulls' Fortresses defeated "
            'or destroyed during the event.',
            "2. Defeat Gnawed Skulls or Crab Spiders, and destroy Gnawed Skulls' Fortresses to gain Ranking Points.",
            '3. Rankings are determined based on accumulated Ranking Points during the event, and individual rewards '
            'can be claimed according to your rank.',
            f'4. You must earn at least {DESTRUCTION_MIN_POINTS:,} points to receive ranking rewards!',
            '',
            '**Tasks** (cumulative tiers, each claimed once you reach the target; more tiers may follow)',
            *[_destruction_task_line(*row) for row in DESTRUCTION_TASKS],
        ],
    },
    {
        'key': 'destruction_ranking',
        'label': '🔥 Destruction Ranking',
        'title': 'Destruction Operation Ranking',
        'lines': [
            f'Requires at least {DESTRUCTION_MIN_POINTS:,} points.',
            '',
            *[_world_mobilization_ranking_line(*row) for row in WORLD_MOBILIZATION_RANKING],
        ],
    },
    {
        'key': 'goat',
        'label': '🐐 Throne of the G.O.A.T.',
        'title': 'Throne of the G.O.A.T.',
        'lines': [
            'Challenge a powerful enemy and prove your firepower! Deal devastating damage to the Giant Goat Gorilla '
            'with your Alliance members and claim top ranking honors. A 2-day event that runs on days 3 and 4 of the '
            'Land of the Abyss, alongside Bender Call to Arms, and returns on days 8 and 9.',
            '',
            '1. Claim rewards based on the accumulated damage dealt to the Giant Goat Gorilla during the event.',
            '2. Earn Ranking Points by dealing damage to the Giant Goat Gorilla.',
            '3. Rankings are determined by the Ranking Points achieved during the event, and individual rewards can be '
            'earned according to your rank.',
            f'4. You must earn at least {GOAT_MIN_POINTS:,} points to receive ranking rewards!',
            '',
            '**Damage Dealt** (cumulative tiers, each claimed once you have dealt that much)',
            *[_goat_task_line(*row) for row in GOAT_TASKS],
        ],
    },
    {
        'key': 'goat_ranking',
        'label': '🐐 G.O.A.T. Ranking',
        'title': 'Throne of the G.O.A.T. Ranking',
        'lines': [
            f'Requires at least {GOAT_MIN_POINTS:,} points.',
            '',
            *[_goat_ranking_line(*row) for row in GOAT_RANKING],
        ],
    },
    {
        'key': 'master_battlefield',
        'label': '⚔️ Master of the Battlefield',
        'title': 'Master of the Battlefield',
        'lines': [
            "Caused by Glowworm's dark ruse, inevitable battles against other Worlds have begun! Defeat enemies from "
            'other Worlds, survive the battles, and claim the ultimate glory!',
            '',
            '1. Claim rewards according to the War Points acquired during the event.',
            '2. War Points come from battles against troops of Leaders from other Worlds in the Land of the Abyss '
            '(not from attacking Leaders of your own World); the points per bender are on the Valor page.',
            '3. Rankings are determined by the accumulated War Points during the event, and individual rewards can be '
            'claimed according to your rank.',
            f'4. You must earn at least {MASTER_BATTLEFIELD_MIN_POINTS:,} points to receive ranking rewards!',
            '',
            '**Acquire War Points** (cumulative tiers, each claimed once you have earned that many)',
            *[_master_task_line(*row) for row in MASTER_BATTLEFIELD_TASKS],
        ],
    },
    {
        'key': 'master_battlefield_ranking',
        'label': '⚔️ Master of the Battlefield Ranking',
        'title': 'Master of the Battlefield Ranking',
        'lines': [
            f'Requires at least {MASTER_BATTLEFIELD_MIN_POINTS:,} points.',
            '',
            *[_darkness_ranking_line(*row) for row in DARKNESS_RANKING],
        ],
    },
    {
        'key': 'world_mobilization',
        'label': '⏳ World Mobilization',
        'title': 'World Mobilization',
        'lines': [
            'Victory on a fierce battlefield depends on fast, precise reinforcement! Pour resources and speedups into '
            'healing your wounded Benders, restore your Power quickly, and claim top ranking honors. Runs alongside '
            'Master of the Battlefield.',
            '',
            '1. Claim rewards based on the amount of resources and speedups used during the event.',
            '2. Earn Ranking Points by using resources and speedup items.',
            '3. Rankings are determined by the accumulated Ranking Points during the event, and individual rewards can '
            'be claimed according to your rank.',
            f'4. You must earn at least {WORLD_MOBILIZATION_MIN_POINTS:,} points to receive ranking rewards!',
            '',
            '**Resources and Speedups Used** (each task claimed once you reach its target)',
            *[_world_mobilization_task_line(*row) for row in WORLD_MOBILIZATION_TASKS],
        ],
    },
    {
        'key': 'world_mobilization_ranking',
        'label': '⏳ World Mobilization Ranking',
        'title': 'World Mobilization Ranking',
        'lines': [
            f'Requires at least {WORLD_MOBILIZATION_MIN_POINTS:,} points.',
            '',
            *[_world_mobilization_ranking_line(*row) for row in WORLD_MOBILIZATION_RANKING],
        ],
    },
    {
        'key': 'all_out_war',
        'label': '🔥 All-Out War',
        'title': 'All-Out War',
        'lines': [
            'Loud battle cries echo across all fronts. There is no stepping back now. Commit everything you have to '
            'expand your power and crush your enemies. Prove your might to the World through the All-Out War! A 2-day '
            'event that runs on the last 2 days of the Land of the Abyss.',
            '',
            '1. Claim rewards based on the completion of each mission during the event.',
            '2. War Points can only be earned through battles against Leaders from other Worlds (not by attacking '
            'Leaders from the same World).',
            '3. Earn Ranking Points through battles, recruitment, and the use of speedups and resources.',
            '4. Rankings are determined based on accumulated Ranking Points during the event, and individual rewards '
            'can be claimed according to your rank.',
            f'5. You must earn at least {ALL_OUT_WAR_MIN_POINTS:,} points to receive ranking rewards!',
            '',
            '**Missions** (each claimed once you reach the target)',
            *[_all_out_war_task_line(*row) for row in ALL_OUT_WAR_TASKS],
        ],
    },
    {
        'key': 'all_out_war_ranking',
        'label': '🔥 All-Out War Ranking',
        'title': 'All-Out War Ranking',
        'lines': [
            f'Requires at least {ALL_OUT_WAR_MIN_POINTS:,} points.',
            '',
            *[_all_out_war_ranking_line(*row) for row in ALL_OUT_WAR_RANKING],
        ],
    },
    {
        'key': 'dailygoals',
        'label': '📅 Daily Goals',
        'title': 'Daily Goals',
        'lines': [
            'When the Land of the Abyss opens, Daily Goals are given every day according to the Abyss Chronicles and are '
            'completed through activity in the Land of the Abyss. They reset daily at about 00:00 UTC.',
            '',
            f"Every goal gives **10** {_prelude_emoji('svs_point')}SvS Daily Points, **200** {_prelude_emoji('darkstone')}"
            f"Darkstone, **2** {_prelude_emoji('healing')}Healing Speedup 5m and **1** {_prelude_emoji('resource_chest')}"
            'Lv.5 Custom Resource Chest. Reach 30, 60 and 90 points for the milestone chests (contents not known yet).',
            '',
            *[f"• **{goal}** ({target:,})" for goal, target in DAILY_GOALS],
        ],
    },
]

EVENT_CONTENT['glowworms-ruse'].update(
    guide=_PRELUDE['guide'],
    pages=SVS_PAGES,
    tasks=_PRELUDE['tasks'] + [{
        'title': 'Valor Achievements',
        'description': "War Points in Glowworm's Ruse. Rewards: Honor Points, Anima Crystals, 1h Speedups, Lv.5 "
                       'Resource Chests.',
        'stage': False,
        'lines': [_valor_line(level, *row) for level, row in enumerate(VALOR_ACHIEVEMENTS, start=1)],
    }, {
        'title': 'Devotion Achievements',
        'description': 'Lightstones donated. Rewards: Honor, Gear Chests, 1h Speedups, Resource Chests.',
        'stage': False,
        'lines': [_devotion_line(level, *row) for level, row in enumerate(DEVOTION_ACHIEVEMENTS, start=1)],
    }, {
        'title': 'Mastery Achievements',
        'description': 'Lightcore Researches completed. Rewards: Honor, Companion Chests, 1h Speedups, Resource Chests.',
        'stage': False,
        'lines': [_mastery_line(level, *row) for level, row in enumerate(MASTERY_ACHIEVEMENTS, start=1)],
    }, {
        'title': 'Domination Missions',
        'description': 'Alliance/World captures in the Land of the Abyss. Rewards: Honor, Legendary Spirit Shard or '
                       'Badge, 1h Speedups, Resource Chests. Claimable for 71 hours after the event; each mission '
                       'needs the listed achievement levels.',
        'stage': False,
        'lines': [_domination_line(*row) for row in DOMINATION_MISSIONS],
    }],
    rewards=_PRELUDE['rewards'] + [{
        'title': 'Valor Ranking',
        'description': 'Paid when the Abyss Chronicles end. Requires at least 10,000,000 War Points.',
        'lines': [_valor_ranking_line(*row) for row in VALOR_RANKING],
    }, {
        'title': 'Devotion Ranking',
        'description': 'Paid when the Abyss Chronicles end. Requires at least 200,000 Lightstones donated.',
        'lines': [_devotion_ranking_line(*row) for row in DEVOTION_RANKING],
    }, {
        'title': 'Mastery Ranking',
        'description': 'Paid when the Abyss Chronicles end. Requires at least 50 Lightcore Researches completed.',
        'lines': [_mastery_ranking_line(*row) for row in MASTERY_RANKING],
    }],
    stage_tips=PRELUDE_STAGE_TIPS,
    stage_label='Glowworm Prelude',
)
