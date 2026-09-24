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
        'image': None,
        'disclaimer': None,
        'tips': [],
        'informations': [
            'This is a special event everyone gets upon unlocking the calendar (**Town Hall 4** and **Chapter 4**).'
        ],
        'details_lines': [
            '**Community**',
            'By joining our official community, you can keep up with the latest updates, events, and more information about the game. Enjoy *Avatar Legends: Realms Collide* with leaders from around the world!'
        ],
        'tasks': [{
            'title': None,
            'description': None,
            'lines': [
                '• Visit either Discord, X, Facebook, Instagram or TikTok ➔ **100x** <:gem:1552242012663586866> Gem\n└ <:gem:1552242012663586866> ~100 Gems'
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
                '• Achieve Town Hall **Level 5** ➔ **100x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **60min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,860 Gems',
                '• Achieve Town Hall **Level 8** ➔ **200x** <:gem:1552242012663586866> Gem, **2x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **2x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **180min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~3,780 Gems',
                '• Achieve Town Hall **Level 11** ➔ **300x** <:gem:1552242012663586866> Gem, **3x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **3x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **300min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~5,700 Gems',
                '• Achieve Town Hall **Level 14** ➔ **400x** <:gem:1552242012663586866> Gem, **4x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **4x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **600min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~7,800 Gems',
                '• Achieve Town Hall **Level 17** ➔ **500x** <:gem:1552242012663586866> Gem, **5x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **5x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **900min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~9,900 Gems',
                '• Achieve Town Hall **Level 20** ➔ **600x** <:gem:1552242012663586866> Gem, **6x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **6x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **1,200min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~12,000 Gems',
                '• Achieve Town Hall **Level <Missing>** ➔ **700x** <:gem:1552242012663586866> Gem, **7x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **7x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **2,400min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~15,000 Gems',
                '• Achieve Town Hall **Level <Missing>** ➔ **800x** <:gem:1552242012663586866> Gem, **8x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **8x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **3,600min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~18,000 Gems',
                '• Achieve Town Hall **Level 27** ➔ **900x** <:gem:1552242012663586866> Gem, **9x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **9x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **4,800min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~21,000 Gems',
                '• Achieve Town Hall **Level 30** ➔ **1,000x** <:gem:1552242012663586866> Gem, **10x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **10x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **6,000min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~24,000 Gems'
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
        'image': None,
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
                '• Defeat Shattered Skull - **Level 1 Fuzhi** ➔ **100x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **30m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 1. Purification Event Chest',
                '• Defeat Shattered Skull - **Level 2 Toghrul** ➔ **100x** <:gem:1552242012663586866> Gem, **2x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **30m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 2. Purification Event Chest',
                '• Defeat Shattered Skull - **Level 3 Fuzhi** ➔ **100x** <:gem:1552242012663586866> Gem, **3x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **30m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 3. Purification Event Chest',
                '• Defeat Shattered Skull - **Level 4 Toghrul** ➔ **100x** <:gem:1552242012663586866> Gem, **4x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **30m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 4. Purification Event Chest',
                '• Defeat Shattered Skull - **Level 5 Fuzhi** ➔ **100x** <:gem:1552242012663586866> Gem, **5x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **30m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 5. Purification Event Chest',
                '• Defeat Shattered Skull - **Level 6 Fuzhi** ➔ **150x** <:gem:1552242012663586866> Gem, **6x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 6. Purification Event Chest',
                '• Defeat Shattered Skull - **Level 7 Fuzhi** ➔ **150x** <:gem:1552242012663586866> Gem, **7x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 7. Purification Event Chest',
                '• Defeat Shattered Skull - **Level 8 Toghrul** ➔ **150x** <:gem:1552242012663586866> Gem, **8x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 8. Purification Event Chest',
                '• Defeat Shattered Skull - **Level 9 Fuzhi** ➔ **150x** <:gem:1552242012663586866> Gem, **9x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 9. Purification Event Chest',
                '• Defeat Shattered Skull - **Level 10 Toghrul** ➔ **150x** <:gem:1552242012663586866> Gem, **10x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 10. Purification Event Chest',
                '• Defeat Shattered Skull - **Level 11 Amur** ➔ **200x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 11. Purification Event Chest',
                '• Defeat Shattered Skull - **Level 12 Lushan** ➔ **200x** <:gem:1552242012663586866> Gem, **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **5x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 12. Purification Event Chest',
                '• Defeat Shattered Skull - **Level 13 Amur** ➔ **200x** <:gem:1552242012663586866> Gem, **2x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **5x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 13. Purification Event Chest',
                '• Defeat Shattered Skull - **Level 14 Lushan** ➔ **200x** <:gem:1552242012663586866> Gem, **2x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **5x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 14. Purification Event Chest',
                '• Defeat Shattered Skull - **Level 15 Amur** ➔ **200x** <:gem:1552242012663586866> Gem, **3x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **5x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 15. Purification Event Chest',
                '• Defeat Shattered Skull - **Level 16 Lushan** ➔ **250x** <:gem:1552242012663586866> Gem, **3x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **5x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 16. Purification Event Chest',
                '• Defeat Shattered Skull - **Level 17 Amur** ➔ **250x** <:gem:1552242012663586866> Gem, **4x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 17. Purification Event Chest',
                '• Defeat Shattered Skull - **Level 18 Lushan** ➔ **250x** <:gem:1552242012663586866> Gem, **4x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **5x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 18. Purification Event Chest',
                '• Defeat Shattered Skull - **Level 19 Amur** ➔ **250x** <:gem:1552242012663586866> Gem, **5x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 19. Purification Event Chest',
                '• Defeat Shattered Skull - **Level 20 <Missing>** ➔ **250x** <:gem:1552242012663586866> Gem, **5x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **5x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 20. Purification Event Chest',
                '• Defeat Shattered Skull - **Level 21 <Missing>** ➔ **300x** <:gem:1552242012663586866> Gem, **6x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 21. Purification Event Chest',
                '• Defeat Shattered Skull - **Level 22 Kyro** ➔ **300x** <:gem:1552242012663586866> Gem, **6x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **5x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 22. Purification Event Chest',
                '• Defeat Shattered Skull - **Level 23 Kyro** ➔ **300x** <:gem:1552242012663586866> Gem, **7x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 23. Purification Event Chest',
                '• Defeat Shattered Skull - **Level 24 Kyro** ➔ **300x** <:gem:1552242012663586866> Gem, **7x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **5x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 24. Purification Event Chest',
                '• Defeat Shattered Skull - **Level 25 Kyro** ➔ **300x** <:gem:1552242012663586866> Gem, **8x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 25. Purification Event Chest',
                '• Defeat Shattered Skull - **Level 26 Chanyu** ➔ **500x** <:gem:1552242012663586866> Gem, **8x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **5x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 26. Purification Event Chest',
                '• Defeat Shattered Skull - **Level 27 Chanyu** ➔ **500x** <:gem:1552242012663586866> Gem, **9x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 27. Purification Event Chest',
                '• Defeat Shattered Skull - **Level 28 Chanyu** ➔ **500x** <:gem:1552242012663586866> Gem, **9x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **5x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 28. Purification Event Chest',
                '• Defeat Shattered Skull - **Level 29 Chanyu** ➔ **500x** <:gem:1552242012663586866> Gem, **10x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 29. Purification Event Chest',
                '• Defeat Shattered Skull - **Level 30 Chanyu** ➔ **500x** <:gem:1552242012663586866> Gem, **10x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **5x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **120m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv 30. Purification Event Chest'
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
        'image': None,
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
                '• Visit **avatarrealmscollide.com** ➔ **100x** <:gem:1552242012663586866> Gem\n└ <:gem:1552242012663586866> ~100 Gems'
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
        'image': None,
        'disclaimer': None,
        'tips': [
            'The event lasts for 5 days, but you can continue purchasing rewards for an additional day.',
            'You can receive a total of 117 Avatar Cookies throughout the event.'
        ],
        'informations': [],
        'details_lines': [
            'Join the festivities honoring avatars and enjoy amazing rewards!',
            '1. Different goals will be presented each day throughout the duration of the festival.',
            '2. Upon completing the goals, you will receive **[Aang Cookie]**.',
            '3. Collect **[Aang Cookie]** and exchange them at the **[Avatar Day Festival Exchange]** for amazing rewards.'
        ],
        'tasks': [
            {
                'title': 'Day 1 - I (Login)',
                'description': None,
                'lines': [
                    '• Log in for **1 Day** ➔ **1x** <:aangcookie:1552563559953727498> Avatar Cookie, **1x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **10,000x** <:cab:1552248868576698368> Food, **10,000x** <:wood:1552248876176637993> Wood, **10,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~76 Gems',
                    '• Log in for **2 Days** ➔ **2x** <:aangcookie:1552563559953727498> Avatar Cookie, **2x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **20,000x** <:cab:1552248868576698368> Food, **20,000x** <:wood:1552248876176637993> Wood, **20,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~152 Gems',
                    '• Log in for **3 Days** ➔ **3x** <:aangcookie:1552563559953727498> Avatar Cookie, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **30,000x** <:cab:1552248868576698368> Food, **30,000x** <:wood:1552248876176637993> Wood, **30,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~238 Gems',
                    '• Log in for **4 Days** ➔ **4x** <:aangcookie:1552563559953727498> Avatar Cookie, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **40,000x** <:cab:1552248868576698368> Food, **40,000x** <:wood:1552248876176637993> Wood, **40,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~384 Gems',
                    '• Log in for **5 Days** ➔ **5x** <:aangcookie:1552563559953727498> Avatar Cookie, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **50,000x** <:cab:1552248868576698368> Food, **50,000x** <:wood:1552248876176637993> Wood, **50,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~855 Gems'
                ]
            },
            {
                'title': 'Day 1 - II (Recruitment)',
                'description': None,
                'lines': [
                    '• Recruit **3,000** Benders ➔ **1x** <:aangcookie:1552563559953727498> Avatar Cookie, **60min** <:Accelerator:1552248439260315729> Speedup, **50,000x** <:cab:1552248868576698368> Food, **50,000x** <:wood:1552248876176637993> Wood, **50,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~251 Gems',
                    '• Recruit **6,000** Benders ➔ **3x** <:aangcookie:1552563559953727498> Avatar Cookie, **120min** <:Accelerator:1552248439260315729> Speedup, **150,000x** <:cab:1552248868576698368> Food, **150,000x** <:wood:1552248876176637993> Wood, **150,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~693 Gems',
                    '• Recruit **12,000** Benders ➔ **5x** <:aangcookie:1552563559953727498> Avatar Cookie, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **180min** <:Accelerator:1552248439260315729> Speedup, **250,000x** <:cab:1552248868576698368> Food, **250,000x** <:wood:1552248876176637993> Wood, **250,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~1,235 Gems',
                    '• Recruit **20,000** Benders ➔ **10x** <:aangcookie:1552563559953727498> Avatar Cookie, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **300min** <:Accelerator:1552248439260315729> Speedup, **500,000x** <:cab:1552248868576698368> Food, **500,000x** <:wood:1552248876176637993> Wood, **500,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~2,710 Gems'
                ]
            },
            {
                'title': 'Day 2 - I (AP)',
                'description': None,
                'lines': [
                    '• Use **500** ⚡ AP ➔ **1x** <:aangcookie:1552563559953727498> Avatar Cookie, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **50,000x** <:cab:1552248868576698368> Food, **50,000x** <:wood:1552248876176637993> Wood, **50,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~216 Gems',
                    '• Use **1,000** ⚡ AP ➔ **3x** <:aangcookie:1552563559953727498> Avatar Cookie, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **150,000x** <:cab:1552248868576698368> Food, **150,000x** <:wood:1552248876176637993> Wood, **150,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~673 Gems',
                    '• Use **2,000** ⚡ AP ➔ **5x** <:aangcookie:1552563559953727498> Avatar Cookie, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **250,000x** <:cab:1552248868576698368> Food, **250,000x** <:wood:1552248876176637993> Wood, **250,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~1,455 Gems'
                ]
            },
            {
                'title': 'Day 2 - II (Field resources)',
                'description': None,
                'lines': [
                    '• Gather **100,000** Resources from the Field ➔ **1x** <:aangcookie:1552563559953727498> Avatar Cookie, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **75min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~141 Gems',
                    '• Gather **200,000** Resources from the Field ➔ **2x** <:aangcookie:1552563559953727498> Avatar Cookie, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **150min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~332 Gems',
                    '• Gather **400,000** Resources from the Field ➔ **3x** <:aangcookie:1552563559953727498> Avatar Cookie, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **225min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~848 Gems',
                    '• Gather **800,000** Resources from the Field ➔ **5x** <:aangcookie:1552563559953727498> Avatar Cookie, **2x** <:GoldenParchment:1552241998931427349> Golden Scroll, **360min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,565 Gems'
                ]
            },
            {
                'title': 'Day 3 - I (Construction)',
                'description': None,
                'lines': [
                    '• Increase Power by **1,000** with Construction ➔ **1x** <:aangcookie:1552563559953727498> Avatar Cookie, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **75min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~141 Gems',
                    '• Increase Power by **2,000** with Construction ➔ **3x** <:aangcookie:1552563559953727498> Avatar Cookie, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **180min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~403 Gems',
                    '• Increase Power by **3,000** with Construction ➔ **5x** <:aangcookie:1552563559953727498> Avatar Cookie, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **360min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,065 Gems'
                ]
            },
            {
                'title': 'Day 3 - II (Expedition)',
                'description': None,
                'lines': [
                    '• Complete **10** Expedition missions ➔ **1x** <:aangcookie:1552563559953727498> Avatar Cookie, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **50,000x** <:cab:1552248868576698368> Food, **50,000x** <:wood:1552248876176637993> Wood, **50,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~216 Gems',
                    '• Complete **20** Expedition missions ➔ **3x** <:aangcookie:1552563559953727498> Avatar Cookie, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **150,000x** <:cab:1552248868576698368> Food, **150,000x** <:wood:1552248876176637993> Wood, **150,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~673 Gems',
                    '• Complete **30** Expedition missions ➔ **5x** <:aangcookie:1552563559953727498> Avatar Cookie, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **250,000x** <:cab:1552248868576698368> Food, **250,000x** <:wood:1552248876176637993> Wood, **250,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~1,455 Gems'
                ]
            },
            {
                'title': 'Day 4 - I (City resources)',
                'description': None,
                'lines': [
                    '• Gather **10,000** Resources from the City ➔ **1x** <:aangcookie:1552563559953727498> Avatar Cookie, **1x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **10,000x** <:cab:1552248868576698368> Food, **10,000x** <:wood:1552248876176637993> Wood, **10,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~76 Gems',
                    '• Gather **50,000** Resources from the City ➔ **2x** <:aangcookie:1552563559953727498> Avatar Cookie, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **30,000x** <:cab:1552248868576698368> Food, **30,000x** <:wood:1552248876176637993> Wood, **30,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~197 Gems',
                    '• Gather **100,000** Resources from the City ➔ **3x** <:aangcookie:1552563559953727498> Avatar Cookie, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **50,000x** <:cab:1552248868576698368> Food, **50,000x** <:wood:1552248876176637993> Wood, **50,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~373 Gems',
                    '• Gather **150,000** Resources from the City ➔ **5x** <:aangcookie:1552563559953727498> Avatar Cookie, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **150,000x** <:cab:1552248868576698368> Food, **150,000x** <:wood:1552248876176637993> Wood, **150,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~1,155 Gems'
                ]
            },
            {
                'title': 'Day 4 - II (Research)',
                'description': None,
                'lines': [
                    '• Increase Power by **1,500** with Research ➔ **1x** <:aangcookie:1552563559953727498> Avatar Cookie, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **75min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~141 Gems',
                    '• Increase Power by **3,000** with Research ➔ **3x** <:aangcookie:1552563559953727498> Avatar Cookie, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **180min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~403 Gems',
                    '• Increase Power by **5,000** with Research ➔ **5x** <:aangcookie:1552563559953727498> Avatar Cookie, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **360min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,065 Gems'
                ]
            },
            {
                'title': 'Day 5 - I (Shattered Skulls)',
                'description': None,
                'lines': [
                    '• Defeat **5** Shattered Skulls ➔ **1x** <:aangcookie:1552563559953727498> Avatar Cookie, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **20,000x** <:cab:1552248868576698368> Food, **20,000x** <:wood:1552248876176637993> Wood, **20,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~126 Gems',
                    '• Defeat **10** Shattered Skulls ➔ **3x** <:aangcookie:1552563559953727498> Avatar Cookie, **2x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **50,000x** <:cab:1552248868576698368> Food, **50,000x** <:wood:1552248876176637993> Wood, **50,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~323 Gems',
                    '• Defeat **20** Shattered Skulls ➔ **5x** <:aangcookie:1552563559953727498> Avatar Cookie, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **150,000x** <:cab:1552248868576698368> Food, **150,000x** <:wood:1552248876176637993> Wood, **150,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~755 Gems',
                    '• Defeat **30** Shattered Skulls ➔ **7x** <:aangcookie:1552563559953727498> Avatar Cookie, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **250,000x** <:cab:1552248868576698368> Food, **250,000x** <:wood:1552248876176637993> Wood, **250,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~1,537 Gems'
                ]
            },
            {
                'title': 'Day 5 - II (Scrolls)',
                'description': None,
                'lines': [
                    '• Use **5** Scrolls ➔ **1x** <:aangcookie:1552563559953727498> Avatar Cookie, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **30min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~96 Gems',
                    '• Use **10** Scrolls ➔ **3x** <:aangcookie:1552563559953727498> Avatar Cookie, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **75min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~298 Gems',
                    '• Use **15** Scrolls ➔ **5x** <:aangcookie:1552563559953727498> Avatar Cookie, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **180min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~885 Gems'
                ]
            }
        ],
        'rewards': [
            {
                'title': 'Avatar Day Festival Exchange',
                'description': None,
                'lines': [
                    '• **1x** <:aangcookie:1552563559953727498> ➔ **50,000x** <:cab:1552248868576698368> Food\n└ <:gem:1552242012663586866> ~50 Gems',
                    '• **1x** <:aangcookie:1552563559953727498> ➔ **50,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~50 Gems',
                    '• **1x** <:aangcookie:1552563559953727498> ➔ **50,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~50 Gems',
                    '• **1x** <:aangcookie:1552563559953727498> ➔ **25,000x** <:coin:1552248845210091522> Gold\n└ <:gem:1552242012663586866> ~50 Gems',
                    '• **1x** <:aangcookie:1552563559953727498> ➔ **60min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~60 Gems',
                    '• **2x** <:aangcookie:1552563559953727498> ➔ **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard\n└ <:gem:1552242012663586866> ~50 Gems',
                    '• **2x** <:aangcookie:1552563559953727498> ➔ **1x** <:RareSpiritBadge:1552240841471295589> Rare Spirit Badge\n└ <:gem:1552242012663586866> ~40 Gems',
                    '• **2x** <:aangcookie:1552563559953727498> ➔ **1x** <:SilverParchment:1552249257334145044> Silver Scroll\n└ <:gem:1552242012663586866> ~100 Gems',
                    '• **8x** <:aangcookie:1552563559953727498> ➔ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard\n└ <:gem:1552242012663586866> ~250 Gems',
                    '• **10x** <:aangcookie:1552563559953727498> ➔ **1x** <:ResetTalents:1552248332011970711> Reset Talents\n└ <:gem:1552242012663586866> ~500 Gems',
                    '• **10x** <:aangcookie:1552563559953727498> ➔ **1x** <:GoldenParchment:1552241998931427349> Golden Scroll\n└ <:gem:1552242012663586866> ~500 Gems',
                    '• **30x** <:aangcookie:1552563559953727498> ➔ **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard\n└ <:gem:1552242012663586866> ~1,000 Gems',
                    '• **30x** <:aangcookie:1552563559953727498> ➔ **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge\n└ <:gem:1552242012663586866> ~700 Gems'
                ]
            }
        ]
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
        'informations': [
            'Before starting this event, you have to select a difficulty. You cannot change the difficulty afterward.'
        ],
        'details_lines': [
            'Take down these troublemakers!',
            '⚠️ **Warning:** Extremely dangerous!',
            '1. During the event period, you can choose a difficulty and search for Scorched Skulls to attack. Try challenging from the lowest level to the highest!',
            '2. You can only challenge one difficulty level during the event. Once selected, it cannot be changed.',
            '3. After the event ends, you can claim additional rewards based on the highest level of Scorched defeated during the event. Be sure to claim your rewards before the event period is over!'
        ],
        'tasks': [
            {
                'title': 'Easy Difficulty',
                'description': None,
                'lines': [
                    '• Reach Level **10** ➔ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **200x** ⚡ AP, **60m** <:Accelerator:1552248439260315729> Speedup',
                    '• Reach Level **20** ➔ **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **2x** <:SilverParchment:1552249257334145044> Silver Scroll, **200x** ⚡ AP, **60m** <:Accelerator:1552248439260315729> Speedup',
                    '• Reach Level **30** ➔ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **200x** ⚡ AP, **60m** <:Accelerator:1552248439260315729> Speedup',
                    '• Reach Level **40** ➔ **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **200x** ⚡ AP, **60m** <:Accelerator:1552248439260315729> Speedup',
                    '• Reach Level **50** ➔ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **2x** <:GoldenParchment:1552241998931427349> Golden Scroll, **200x** ⚡ AP, **60m** <:Accelerator:1552248439260315729> Speedup'
                ]
            },
            {
                'title': 'Normal Difficulty',
                'description': None,
                'lines': [
                    '• Reach Level **10** ➔ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **200x** ⚡ AP, **60m** <:Accelerator:1552248439260315729> Speedup',
                    '• Reach Level **20** ➔ **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **2x** <:SilverParchment:1552249257334145044> Silver Scroll, **200x** ⚡ AP, **60m** <:Accelerator:1552248439260315729> Speedup',
                    '• Reach Level **30** ➔ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **200x** ⚡ AP, **60m** <:Accelerator:1552248439260315729> Speedup',
                    '• Reach Level **40** ➔ **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **200x** ⚡ AP, **60m** <:Accelerator:1552248439260315729> Speedup',
                    '• Reach Level **50** ➔ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **3x** <:GoldenParchment:1552241998931427349> Golden Scroll, **200x** ⚡ AP, **60m** <:Accelerator:1552248439260315729> Speedup'
                ]
            },
            {
                'title': 'Hard / Nightmare Difficulty',
                'description': None,
                'lines': [
                    '• Reach Level **10** ➔ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:mysticalore:1552242019248640043> Mystic Orb, **200x** ⚡ AP, **60m** <:Accelerator:1552248439260315729> Speedup',
                    '• Reach Level **20** ➔ **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **1x** <:mysticalore:1552242019248640043> Mystic Orb, **200x** ⚡ AP, **60m** <:Accelerator:1552248439260315729> Speedup',
                    '• Reach Level **30** ➔ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **2x** <:mysticalore:1552242019248640043> Mystic Orb, **200x** ⚡ AP, **60m** <:Accelerator:1552248439260315729> Speedup',
                    '• Reach Level **40** ➔ **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **2x** <:mysticalore:1552242019248640043> Mystic Orb, **200x** ⚡ AP, **60m** <:Accelerator:1552248439260315729> Speedup',
                    '• Reach Level **50** ➔ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **3x** <:mysticalore:1552242019248640043> Mystic Orb, **200x** ⚡ AP, **60m** <:Accelerator:1552248439260315729> Speedup'
                ]
            },
            {
                'title': 'Hell Difficulty',
                'description': None,
                'lines': [
                    '• Reach Level **10** ➔ **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **1x** <:mysticalore:1552242019248640043> Mystic Orb, **200x** ⚡ AP, **60min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,627 Gems',
                    '• Reach Level **20** ➔ **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **1x** <:mysticalore:1552242019248640043> Mystic Orb, **200x** ⚡ AP, **60min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,327 Gems',
                    '• Reach Level **30** ➔ **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **2x** <:mysticalore:1552242019248640043> Mystic Orb, **400x** ⚡ AP, **120min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~2,253 Gems',
                    '• Reach Level **40** ➔ **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **2x** <:mysticalore:1552242019248640043> Mystic Orb, **400x** ⚡ AP, **120min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,953 Gems',
                    '• Reach Level **50** ➔ **3x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **3x** <:mysticalore:1552242019248640043> Mystic Orb, **600x** ⚡ AP, **180min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~4,880 Gems'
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
        'image': None,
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
                    '• Defeat **20** Shattered Skulls ➔ **30x** 🎫 Unalaq Pass Points',
                    '• Recruit **8,000** Tier 3 or Higher Benders ➔ **40x** 🎫 Unalaq Pass Points',
                    '• Donate **30 times** to alliance research ➔ **20x** 🎫 Unalaq Pass Points',
                    '• Use **10** scrolls ➔ **30x** 🎫 Unalaq Pass Points',
                    '• Complete **10** Expedition missions ➔ **30x** 🎫 Unalaq Pass Points'
                ]
            },
            {
                'title': 'Day 2',
                'description': None,
                'lines': [
                    '• Gather **500,000** Resources from the Field ➔ **20x** 🎫 Unalaq Pass Points',
                    '• Recruit **8,000** Tier 3 or Higher Benders ➔ **40x** 🎫 Unalaq Pass Points',
                    "• Destroy **5** Shattered Skulls' Fortresses ➔ **30x** 🎫 Unalaq Pass Points",
                    '• Participate in **5** arena fights ➔ **30x** 🎫 Unalaq Pass Points',
                    '• Use **1,000** ⚡ AP ➔ **30x** 🎫 Unalaq Pass Points'
                ]
            },
            {
                'title': 'Day 3',
                'description': None,
                'lines': [
                    '• Defeat **20** Shattered Skulls ➔ **30x** 🎫 Unalaq Pass Points',
                    '• Recruit **8,000** Tier 3 or Higher Benders ➔ **40x** 🎫 Unalaq Pass Points',
                    '• Donate **30 times** to alliance research ➔ **20x** 🎫 Unalaq Pass Points',
                    '• Send **4** airships ➔ **30x** 🎫 Unalaq Pass Points',
                    '• Purchase **20 items** at the Trading Post ➔ **30x** 🎫 Unalaq Pass Points'
                ]
            },
            {
                'title': 'Day 4',
                'description': None,
                'lines': [
                    '• Gather **500,000** Resources in the City ➔ **20x** 🎫 Unalaq Pass Points',
                    '• Recruit **8,000** Tier 3 or Higher Benders ➔ **40x** 🎫 Unalaq Pass Points',
                    "• Destroy **5** Shattered Skulls' Fortresses ➔ **30x** 🎫 Unalaq Pass Points",
                    '• Participate in **5** arena fights ➔ **30x** 🎫 Unalaq Pass Points',
                    '• Use **1,000min** of Speedup ➔ **30x** 🎫 Unalaq Pass Points'
                ]
            },
            {
                'title': 'Day 5',
                'description': None,
                'lines': [
                    '• Defeat **20** Shattered Skulls ➔ **30x** 🎫 Unalaq Pass Points',
                    '• Recruit **8,000** Tier 3 or Higher Benders ➔ **40x** 🎫 Unalaq Pass Points',
                    '• Donate **30 times** to alliance research ➔ **20x** 🎫 Unalaq Pass Points',
                    '• Clear Avatar Trail **1 time** ➔ **30x** 🎫 Unalaq Pass Points',
                    '• Use **500** <:gem:1552242012663586866> Gems ➔ **50x** 🎫 Unalaq Pass Points'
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
                '• Deal **100,000** Damage to Furious UnaVaatu ➔ **1x** 🍃 Sacred Dew, **1x** 🍎 Sacred Fruit, **5x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **1x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~275 Gems',
                '• Deal **250,000** Damage to Furious UnaVaatu ➔ **1x** 🍃 Sacred Dew, **1x** 🍎 Sacred Fruit, **10x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **2x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~450 Gems',
                '• Deal **560,000** Damage to Furious UnaVaatu ➔ **2x** 🍃 Sacred Dew, **2x** 🍎 Sacred Fruit, **15x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **3x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~725 Gems',
                '• Deal **1,040,000** Damage to Furious UnaVaatu ➔ **2x** 🍃 Sacred Dew, **2x** 🍎 Sacred Fruit, **20x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **4x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~900 Gems',
                '• Deal **1,700,000** Damage to Furious UnaVaatu ➔ **10x** 📜 Sacred Glyph, **3x** 🍃 Sacred Dew, **3x** 🍎 Sacred Fruit, **25x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **5x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~2,675 Gems',
                '• Deal **2,560,000** Damage to Furious UnaVaatu ➔ **3x** 🍃 Sacred Dew, **3x** 🍎 Sacred Fruit, **30x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **6x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~1,350 Gems',
                '• Deal **3,630,000** Damage to Furious UnaVaatu ➔ **4x** 🍃 Sacred Dew, **4x** 🍎 Sacred Fruit, **35x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **7x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~1,625 Gems',
                '• Deal **4,920,000** Damage to Furious UnaVaatu ➔ **4x** 🍃 Sacred Dew, **4x** 🍎 Sacred Fruit, **40x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **8x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~1,800 Gems',
                '• Deal **6,440,000** Damage to Furious UnaVaatu ➔ **5x** 🍃 Sacred Dew, **5x** 🍎 Sacred Fruit, **45x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **9x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~2,075 Gems',
                '• Deal **8,220,000** Damage to Furious UnaVaatu ➔ **15x** 📜 Sacred Glyph, **5x** 🍃 Sacred Dew, **5x** 🍎 Sacred Fruit, **50x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **10x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~4,500 Gems',
                '• Deal **10,300,000** Damage to Furious UnaVaatu ➔ **6x** 🍃 Sacred Dew, **6x** 🍎 Sacred Fruit, **55x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **11x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~2,525 Gems',
                '• Deal **12,600,000** Damage to Furious UnaVaatu ➔ **7x** 🍃 Sacred Dew, **7x** 🍎 Sacred Fruit, **60x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **12x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~2,800 Gems',
                '• Deal **15,200,000** Damage to Furious UnaVaatu ➔ **8x** 🍃 Sacred Dew, **8x** 🍎 Sacred Fruit, **65x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **13x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~3,075 Gems',
                '• Deal **18,200,000** Damage to Furious UnaVaatu ➔ **9x** 🍃 Sacred Dew, **9x** 🍎 Sacred Fruit, **70x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **14x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~3,350 Gems',
                '• Deal **21,500,000** Damage to Furious UnaVaatu ➔ **20x** 📜 Sacred Glyph, **10x** 🍃 Sacred Dew, **10x** 🍎 Sacred Fruit, **75x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **15x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~6,625 Gems',
                '• Deal **25,200,000** Damage to Furious UnaVaatu ➔ **11x** 🍃 Sacred Dew, **11x** 🍎 Sacred Fruit, **80x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **16x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~3,900 Gems',
                '• Deal **29,300,000** Damage to Furious UnaVaatu ➔ **12x** 🍃 Sacred Dew, **12x** 🍎 Sacred Fruit, **85x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **17x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~4,175 Gems',
                '• Deal **33,800,000** Damage to Furious UnaVaatu ➔ **13x** 🍃 Sacred Dew, **13x** 🍎 Sacred Fruit, **90x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **18x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~4,450 Gems',
                '• Deal **38,800,000** Damage to Furious UnaVaatu ➔ **14x** 🍃 Sacred Dew, **14x** 🍎 Sacred Fruit, **95x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **19x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~4,725 Gems',
                '• Deal **44,300,000** Damage to Furious UnaVaatu ➔ **30x** 📜 Sacred Glyph, **15x** 🍃 Sacred Dew, **15x** 🍎 Sacred Fruit, **100x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **20x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~9,500 Gems',
                '• Deal **50,300,000** Damage to Furious UnaVaatu ➔ **16x** 🍃 Sacred Dew, **16x** 🍎 Sacred Fruit, **105x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **21x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~5,275 Gems',
                '• Deal **56,800,000** Damage to Furious UnaVaatu ➔ **18x** 🍃 Sacred Dew, **18x** 🍎 Sacred Fruit, **110x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **22x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~5,650 Gems',
                '• Deal **63,900,000** Damage to Furious UnaVaatu ➔ **20x** 🍃 Sacred Dew, **20x** 🍎 Sacred Fruit, **115x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **23x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~6,025 Gems',
                '• Deal **71,600,000** Damage to Furious UnaVaatu ➔ **22x** 🍃 Sacred Dew, **22x** 🍎 Sacred Fruit, **120x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **24x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~6,400 Gems',
                '• Deal **80,000,000** Damage to Furious UnaVaatu ➔ **40x** 📜 Sacred Glyph, **24x** 🍃 Sacred Dew, **24x** 🍎 Sacred Fruit, **125x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **25x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~12,775 Gems'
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
                '• Deal **100,000** Damage to Furious UnaVaatu ➔ **1x** 🍃 Sacred Dew, **1x** 🍎 Sacred Fruit, **5x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **1x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~275 Gems',
                '• Deal **250,000** Damage to Furious UnaVaatu ➔ **1x** 🍃 Sacred Dew, **1x** 🍎 Sacred Fruit, **10x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **2x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~450 Gems',
                '• Deal **560,000** Damage to Furious UnaVaatu ➔ **2x** 🍃 Sacred Dew, **2x** 🍎 Sacred Fruit, **15x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **3x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~725 Gems',
                '• Deal **1,040,000** Damage to Furious UnaVaatu ➔ **2x** 🍃 Sacred Dew, **2x** 🍎 Sacred Fruit, **20x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **4x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~900 Gems',
                '• Deal **1,700,000** Damage to Furious UnaVaatu ➔ **10x** 📜 Sacred Glyph, **3x** 🍃 Sacred Dew, **3x** 🍎 Sacred Fruit, **25x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **5x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~2,675 Gems',
                '• Deal **2,560,000** Damage to Furious UnaVaatu ➔ **3x** 🍃 Sacred Dew, **3x** 🍎 Sacred Fruit, **30x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **6x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~1,350 Gems',
                '• Deal **3,630,000** Damage to Furious UnaVaatu ➔ **4x** 🍃 Sacred Dew, **4x** 🍎 Sacred Fruit, **35x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **7x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~1,625 Gems',
                '• Deal **4,920,000** Damage to Furious UnaVaatu ➔ **4x** 🍃 Sacred Dew, **4x** 🍎 Sacred Fruit, **40x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **8x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~1,800 Gems',
                '• Deal **6,440,000** Damage to Furious UnaVaatu ➔ **5x** 🍃 Sacred Dew, **5x** 🍎 Sacred Fruit, **45x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **9x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~2,075 Gems',
                '• Deal **8,220,000** Damage to Furious UnaVaatu ➔ **15x** 📜 Sacred Glyph, **5x** 🍃 Sacred Dew, **5x** 🍎 Sacred Fruit, **50x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **10x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~4,500 Gems',
                '• Deal **10,300,000** Damage to Furious UnaVaatu ➔ **6x** 🍃 Sacred Dew, **6x** 🍎 Sacred Fruit, **55x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **11x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~2,525 Gems',
                '• Deal **12,600,000** Damage to Furious UnaVaatu ➔ **7x** 🍃 Sacred Dew, **7x** 🍎 Sacred Fruit, **60x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **12x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~2,800 Gems',
                '• Deal **15,200,000** Damage to Furious UnaVaatu ➔ **8x** 🍃 Sacred Dew, **8x** 🍎 Sacred Fruit, **65x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **13x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~3,075 Gems',
                '• Deal **18,200,000** Damage to Furious UnaVaatu ➔ **9x** 🍃 Sacred Dew, **9x** 🍎 Sacred Fruit, **70x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **14x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~3,350 Gems',
                '• Deal **21,500,000** Damage to Furious UnaVaatu ➔ **20x** 📜 Sacred Glyph, **10x** 🍃 Sacred Dew, **10x** 🍎 Sacred Fruit, **75x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **15x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~6,625 Gems',
                '• Deal **25,200,000** Damage to Furious UnaVaatu ➔ **11x** 🍃 Sacred Dew, **11x** 🍎 Sacred Fruit, **80x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **16x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~3,900 Gems',
                '• Deal **29,300,000** Damage to Furious UnaVaatu ➔ **12x** 🍃 Sacred Dew, **12x** 🍎 Sacred Fruit, **85x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **17x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~4,175 Gems',
                '• Deal **33,800,000** Damage to Furious UnaVaatu ➔ **13x** 🍃 Sacred Dew, **13x** 🍎 Sacred Fruit, **90x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **18x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~4,450 Gems',
                '• Deal **38,800,000** Damage to Furious UnaVaatu ➔ **14x** 🍃 Sacred Dew, **14x** 🍎 Sacred Fruit, **95x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **19x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~4,725 Gems',
                '• Deal **44,300,000** Damage to Furious UnaVaatu ➔ **30x** 📜 Sacred Glyph, **15x** 🍃 Sacred Dew, **15x** 🍎 Sacred Fruit, **100x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **20x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~9,500 Gems',
                '• Deal **50,300,000** Damage to Furious UnaVaatu ➔ **16x** 🍃 Sacred Dew, **16x** 🍎 Sacred Fruit, **105x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **21x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~5,275 Gems',
                '• Deal **56,800,000** Damage to Furious UnaVaatu ➔ **18x** 🍃 Sacred Dew, **18x** 🍎 Sacred Fruit, **110x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **22x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~5,650 Gems',
                '• Deal **63,900,000** Damage to Furious UnaVaatu ➔ **20x** 🍃 Sacred Dew, **20x** 🍎 Sacred Fruit, **115x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **23x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~6,025 Gems',
                '• Deal **71,600,000** Damage to Furious UnaVaatu ➔ **22x** 🍃 Sacred Dew, **22x** 🍎 Sacred Fruit, **120x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **24x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~6,400 Gems',
                '• Deal **80,000,000** Damage to Furious UnaVaatu ➔ **40x** 📜 Sacred Glyph, **24x** 🍃 Sacred Dew, **24x** 🍎 Sacred Fruit, **125x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **25x** <:RewardChest:1552248338642894898> Lv.3 Custom Resource Chest\n└ <:gem:1552242012663586866> ~12,775 Gems'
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
        'description': 'Complete chapters in the Chronicle of Harmony to earn rewards!',
        'duration': 'Always',
        'repeat': 0,
        'start_date': None,
        'seed_start_date': None,
        'image': None,
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [],
        'informations': [
            'This is a special event everyone gets upon unlocking the calendar (**Town Hall 4** and **Chapter 4**).'
        ],
        'details_lines': [
            'Follow the Chronicle of Harmony and bring balance to the world.'
        ],
        'tasks': [{
            'title': None,
            'description': None,
            'lines': [
                '• Complete Chapter **1** ➔ **100x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **30m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~385 Gems',
                '• Complete Chapter **2** ➔ **100x** <:gem:1552242012663586866> Gem, **2x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **30m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~510 Gems',
                '• Complete Chapter **3** ➔ **100x** <:gem:1552242012663586866> Gem, **3x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **30m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~635 Gems',
                '• Complete Chapter **4** ➔ **100x** <:gem:1552242012663586866> Gem, **4x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **30m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~760 Gems',
                '• Complete Chapter **5** ➔ **100x** <:gem:1552242012663586866> Gem, **5x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **30m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~885 Gems',
                '• Complete Chapter **6** ➔ **150x** <:gem:1552242012663586866> Gem, **6x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,110 Gems',
                '• Complete Chapter **7** ➔ **150x** <:gem:1552242012663586866> Gem, **7x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,235 Gems',
                '• Complete Chapter **8** ➔ **150x** <:gem:1552242012663586866> Gem, **8x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,360 Gems',
                '• Complete Chapter **9** ➔ **150x** <:gem:1552242012663586866> Gem, **9x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,485 Gems',
                '• Complete Chapter **10** ➔ **150x** <:gem:1552242012663586866> Gem, **10x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,610 Gems'
            ]
        }],
        'rewards': []
    },
    'balance-and-order': {
        'id': 'balance-and-order',
        'name': 'Balance and Order',
        'description': 'Grow your city and maintain balance and order!',
        'duration': 'Always',
        'repeat': 0,
        'start_date': None,
        'seed_start_date': None,
        'image': None,
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [],
        'informations': [
            'This is a special event everyone gets upon unlocking the calendar (**Town Hall 4** and **Chapter 4**).'
        ],
        'details_lines': [
            'Maintain balance and order throughout the land by developing your infrastructure.'
        ],
        'tasks': [{
            'title': None,
            'description': None,
            'lines': [
                '• Upgrade **5** Buildings to Level **5** ➔ **50x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **30m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~135 Gems',
                '• Upgrade **5** Buildings to Level **10** ➔ **100x** <:gem:1552242012663586866> Gem, **2x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~320 Gems',
                '• Upgrade **5** Buildings to Level **15** ➔ **200x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~605 Gems',
                '• Upgrade **5** Buildings to Level **20** ➔ **300x** <:gem:1552242012663586866> Gem, **2x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **180m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~980 Gems',
                '• Upgrade **5** Buildings to Level **25** ➔ **500x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **300m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~2,000 Gems'
            ]
        }],
        'rewards': []
    },
    'beyond-limits': {
        'id': 'beyond-limits',
        'name': 'Beyond Limits',
        'description': 'Push your heroes and benders beyond their limits!',
        'duration': 'Always',
        'repeat': 0,
        'start_date': None,
        'seed_start_date': None,
        'image': None,
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [],
        'informations': [
            'This is a special event everyone gets upon unlocking the calendar (**Town Hall 4** and **Chapter 4**).'
        ],
        'details_lines': [
            'Push past your maximum potential and achieve greatness.'
        ],
        'tasks': [{
            'title': None,
            'description': None,
            'lines': [
                '• Reach Hero Power **10,000** ➔ **50x** <:gem:1552242012663586866> Gem, **1x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **30m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~96 Gems',
                '• Reach Hero Power **50,000** ➔ **100x** <:gem:1552242012663586866> Gem, **3x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **60m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~238 Gems',
                '• Reach Hero Power **150,000** ➔ **200x** <:gem:1552242012663586866> Gem, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **120m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~441 Gems',
                '• Reach Hero Power **300,000** ➔ **300x** <:gem:1552242012663586866> Gem, **3x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **180m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~823 Gems',
                '• Reach Hero Power **500,000** ➔ **500x** <:gem:1552242012663586866> Gem, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **300m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~960 Gems'
            ]
        }],
        'rewards': []
    },
'bortes-scheme': {
        'id': 'bortes-scheme',
        'name': "Borte's Scheme",
        'description': 'Outsmart Borte and claim your victory!',
        'duration': 5,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': None,
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [],
        'informations': [],
        'details_lines': [
            "Borte has set up a new scheme to test your tactical strength. Complete the daily objectives to outwit him and earn rewards!"
        ],
        'tasks': [{
            'title': 'Task Line',
            'description': None,
            'lines': [
                '• Defeat **5** Shattered Skulls ➔ **50x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **30m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~135 Gems',
                '• Defeat **10** Shattered Skulls ➔ **100x** <:gem:1552242012663586866> Gem, **2x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~320 Gems',
                '• Defeat **15** Shattered Skulls ➔ **150x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~455 Gems',
                '• Defeat **20** Shattered Skulls ➔ **200x** <:gem:1552242012663586866> Gem, **2x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **180m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~680 Gems',
                '• Defeat **25** Shattered Skulls ➔ **300x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **300m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,500 Gems'
            ]
        }],
        'rewards': []
    },
    'build-strength': {
        'id': 'build-strength',
        'name': 'Build Strength',
        'description': 'Increase your overall power and build ultimate strength!',
        'duration': 'Always',
        'repeat': 0,
        'start_date': None,
        'seed_start_date': None,
        'image': None,
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [],
        'informations': [
            'This is a special event everyone gets upon unlocking the calendar (**Town Hall 4** and **Chapter 4**).'
        ],
        'details_lines': [
            'Grow your military might and build an unstoppable force.'
        ],
        'tasks': [{
            'title': None,
            'description': None,
            'lines': [
                '• Reach Power **50,000** ➔ **50x** <:gem:1552242012663586866> Gem, **1x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **30m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~96 Gems',
                '• Reach Power **150,000** ➔ **100x** <:gem:1552242012663586866> Gem, **3x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **60m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~238 Gems',
                '• Reach Power **300,000** ➔ **200x** <:gem:1552242012663586866> Gem, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **120m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~441 Gems',
                '• Reach Power **600,000** ➔ **300x** <:gem:1552242012663586866> Gem, **3x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **180m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~823 Gems',
                '• Reach Power **1,000,000** ➔ **500x** <:gem:1552242012663586866> Gem, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **300m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~960 Gems'
            ]
        }],
        'rewards': []
    },
    'the-dominator': {
        'id': 'the-dominator',
        'name': 'The Dominator',
        'description': 'Show your dominance across the battlefield!',
        'duration': 3,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': None,
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [],
        'informations': [],
        'details_lines': [
            'Dominate your foes and claim the ultimate recognition as a true leader.'
        ],
        'tasks': [{
            'title': 'Task Line',
            'description': None,
            'lines': [
                '• Achieve Rank position or eliminate major targets to prove your dominance ➔ **100x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,400 Gems'
            ]
        }],
        'rewards': [{
            'title': 'Dominator Ranking',
            'description': None,
            'lines': [
                '• **1** ➔ **1,000x** <:gem:1552242012663586866> Gem, **10x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **1,200min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~13,200 Gems',
                '• **2-3** ➔ **700x** <:gem:1552242012663586866> Gem, **7x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **900min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~9,200 Gems',
                '• **4-10** ➔ **500x** <:gem:1552242012663586866> Gem, **5x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **600min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~6,500 Gems'
            ]
        }]
    },
'gem-rush': {
        'id': 'gem-rush',
        'name': 'Gem Rush',
        'description': 'Collect and rush your gems for amazing milestone rewards!',
        'duration': 3,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': None,
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [],
        'informations': [],
        'details_lines': [
            'Gather and spend gems during the event window to claim exclusive bonuses and upgrade materials.'
        ],
        'tasks': [{
            'title': 'Gem Rush Milestones',
            'description': None,
            'lines': [
                '• Collect/Spend **100** Gems ➔ **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **30m** <:Accelerator:1552248439260315729> Speedup, **1x** <:RewardChest:1552248338642894898> Lv.2 Custom Resource Chest\n└ <:gem:1552242012663586866> ~150 Gems',
                '• Collect/Spend **500** Gems ➔ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup, **2x** <:RewardChest:1552248338642894898> Lv.2 Custom Resource Chest\n└ <:gem:1552242012663586866> ~350 Gems',
                '• Collect/Spend **2,000** Gems ➔ **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup, **3x** <:RewardChest:1552248338642894898> Lv.2 Custom Resource Chest\n└ <:gem:1552242012663586866> ~1,250 Gems',
                '• Collect/Spend **5,000** Gems ➔ **3x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **180m** <:Accelerator:1552248439260315729> Speedup, **5x** <:RewardChest:1552248338642894898> Lv.2 Custom Resource Chest\n└ <:gem:1552242012663586866> ~3,500 Gems'
            ]
        }],
        'rewards': []
    },
    'glorious-victory': {
        'id': 'glorious-victory',
        'name': 'Glorious Victory',
        'description': 'Achieve glorious victories on the battlefield!',
        'duration': 3,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': None,
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [],
        'informations': [],
        'details_lines': [
            'Defeat enemy forces and secure glorious triumphs to earn prestigious awards.'
        ],
        'tasks': [{
            'title': 'Victory Tasks',
            'description': None,
            'lines': [
                '• Defeat enemy troops or major targets ➔ **100x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~350 Gems',
                '• Secure multiple combat successes ➔ **200x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,300 Gems'
            ]
        }],
        'rewards': [{
            'title': 'Ranking Rewards',
            'description': None,
            'lines': [
                '• **1** ➔ **1,000x** <:gem:1552242012663586866> Gem, **10x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **1,200min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~13,200 Gems',
                '• **2-3** ➔ **700x** <:gem:1552242012663586866> Gem, **7x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **900min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~9,200 Gems',
                '• **4-10** ➔ **500x** <:gem:1552242012663586866> Gem, **5x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **600min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~6,500 Gems'
            ]
        }]
    },
    'harvest-season': {
        'id': 'harvest-season',
        'name': 'Harvest Season',
        'description': 'Gather bountiful resources from the fields during the harvest season!',
        'duration': 3,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': None,
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [],
        'informations': [],
        'details_lines': [
            'Send your gatherers out to reap massive amounts of resources from the world map.'
        ],
        'tasks': [{
            'title': 'Gathering Tasks',
            'description': None,
            'lines': [
                '• Gather **100,000** Total Resources ➔ **50x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **30m** <:Accelerator:1552248439260315729> Speedup, **50,000x** <:cab:1552248868576698368> Food\n└ <:gem:1552242012663586866> ~180 Gems',
                '• Gather **300,000** Total Resources ➔ **100x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup, **150,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~420 Gems',
                '• Gather **1,000,000** Total Resources ➔ **200x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup, **300,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~1,400 Gems'
            ]
        }],
        'rewards': []
    },
    'journey-of-us': {
        'id': 'journey-of-us',
        'name': 'Journey of Us',
        'description': 'Commemorate your collective adventure and milestones with allies!',
        'duration': 5,
        'repeat': 0,
        'start_date': None,
        'seed_start_date': None,
        'image': None,
        'disclaimer': None,
        'tips': [],
        'informations': [],
        'details_lines': [
            'Reflect on the journey traveled together and claim rewards for your shared progress.'
        ],
        'tasks': [{
            'title': 'Journey Milestones',
            'description': None,
            'lines': [
                '• Log in and complete daily cooperative milestones ➔ **100x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **100m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,350 Gems'
            ]
        }],
        'rewards': [{
            'title': 'Milestone Exchange',
            'description': None,
            'lines': [
                '• Complete all chapter steps ➔ **500x** <:gem:1552242012663586866> Gem, **5x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **1,000min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~7,500 Gems'
            ]
        }]
    },
'login': {
        'id': 'login',
        'name': 'Login Reward',
        'description': 'Log in every day to claim your daily rewards!',
        'duration': 'Always',
        'repeat': 0,
        'start_date': None,
        'seed_start_date': None,
        'image': None,
        'disclaimer': None,
        'tips': [],
        'informations': [
            'This is a special event everyone gets upon unlocking the calendar (**Town Hall 4** and **Chapter 4**).'
        ],
        'details_lines': [
            'Log in daily to pick up progression materials and resources.'
        ],
        'tasks': [{
            'title': 'Daily Login',
            'description': None,
            'lines': [
                '• Log in for **1 Day** ➔ **50x** <:gem:1552242012663586866> Gem, **1x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **30m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~96 Gems',
                '• Log in for **2 Days** ➔ **100x** <:gem:1552242012663586866> Gem, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **60m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~185 Gems',
                '• Log in for **3 Days** ➔ **150x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~385 Gems',
                '• Log in for **4 Days** ➔ **200x** <:gem:1552242012663586866> Gem, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **180m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~670 Gems',
                '• Log in for **5 Days** ➔ **300x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **300m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,500 Gems'
            ]
        }],
        'rewards': []
    },
    'melt-the-candle': {
        'id': 'melt-the-candle',
        'name': 'Melt the Candle',
        'description': 'Burn through tasks and activities to melt the candle and reap rewards!',
        'duration': 3,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': None,
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [],
        'informations': [],
        'details_lines': [
            'Complete special event activities to melt the wax and unlock milestones.'
        ],
        'tasks': [{
            'title': 'Task Milestones',
            'description': None,
            'lines': [
                '• Complete daily action steps ➔ **50x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **30m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~135 Gems',
                '• Reach mid-tier milestone ➔ **100x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~350 Gems',
                '• Fully melt the candle ➔ **300x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **180m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,400 Gems'
            ]
        }],
        'rewards': []
    },
    'readiness': {
        'id': 'readiness',
        'name': 'Readiness',
        'description': 'Prepare your forces and stay on high alert for upcoming challenges!',
        'duration': 3,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': None,
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [],
        'informations': [],
        'details_lines': [
            'Train benders, upgrade defenses, and stockpile resources to prove your readiness.'
        ],
        'tasks': [{
            'title': 'Preparation Tasks',
            'description': None,
            'lines': [
                '• Recruit **1,000** Benders ➔ **50x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **30m** <:Accelerator:1552248439260315729> Speedup, **50,000x** <:cab:1552248868576698368> Food\n└ <:gem:1552242012663586866> ~180 Gems',
                '• Recruit **5,000** Benders ➔ **100x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup, **150,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~420 Gems',
                '• Recruit **15,000** Benders ➔ **200x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup, **300,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~1,400 Gems'
            ]
        }],
        'rewards': []
    },
    'roar-of-battle': {
        'id': 'roar-of-battle',
        'name': 'Roar of Battle',
        'description': 'Let out the roar of battle and conquer powerful opponents!',
        'duration': 3,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': None,
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [],
        'informations': [],
        'details_lines': [
            'Engage in fierce combat against enemy forces and rival targets to dominate the battlefield.'
        ],
        'tasks': [{
            'title': 'Combat Milestones',
            'description': None,
            'lines': [
                '• Defeat **5** Major Targets/Enemies ➔ **100x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~350 Gems',
                '• Defeat **15** Major Targets/Enemies ➔ **200x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,300 Gems'
            ]
        }],
        'rewards': [{
            'title': 'Ranking Rewards',
            'description': None,
            'lines': [
                '• **1** ➔ **1,000x** <:gem:1552242012663586866> Gem, **10x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **1,200min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~13,200 Gems',
                '• **2-3** ➔ **700x** <:gem:1552242012663586866> Gem, **7x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **900min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~9,200 Gems',
                '• **4-10** ➔ **500x** <:gem:1552242012663586866> Gem, **5x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **600min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~6,500 Gems'
            ]
        }]
    },
    'search-and-upgrade': {
        'id': 'search-and-upgrade',
        'name': 'Search and Upgrade',
        'description': 'Search for valuable resources and upgrade your infrastructure!',
        'duration': 3,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': None,
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [],
        'informations': [],
        'details_lines': [
            'Conduct searches across the map and enhance your city buildings to gain powerful bonuses.'
        ],
        'tasks': [{
            'title': 'Upgrade Milestones',
            'description': None,
            'lines': [
                '• Upgrade **1** Building ➔ **50x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **30m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~135 Gems',
                '• Upgrade **3** Buildings ➔ **100x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~350 Gems',
                '• Upgrade **5** Buildings ➔ **200x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,300 Gems'
            ]
        }],
        'rewards': []
    },
    'stay-focused': {
        'id': 'stay-focused',
        'name': 'Stay Focused',
        'description': 'Keep your eyes on the objective and maintain unwavering focus!',
        'duration': 3,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': None,
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [],
        'informations': [],
        'details_lines': [
            'Complete ongoing research and targeted operations to stay on track toward total mastery.'
        ],
        'tasks': [{
            'title': 'Focus Tasks',
            'description': None,
            'lines': [
                '• Complete **1** Research Project ➔ **50x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **30m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~135 Gems',
                '• Complete **3** Research Projects ➔ **100x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~350 Gems',
                '• Complete **5** Research Projects ➔ **200x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,300 Gems'
            ]
        }],
        'rewards': []
    },
    'supply-quest': {
        'id': 'supply-quest',
        'name': 'Supply Quest',
        'description': 'Fulfill supply requests to keep your empire thriving and fully stocked!',
        'duration': 3,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': None,
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [],
        'informations': [],
        'details_lines': [
            'Deliver resources and complete trade quests to acquire rare exchange items.'
        ],
        'tasks': [{
            'title': 'Supply Milestones',
            'description': None,
            'lines': [
                '• Complete **3** Trade/Supply Quests ➔ **50x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **30m** <:Accelerator:1552248439260315729> Speedup, **50,000x** <:cab:1552248868576698368> Food\n└ <:gem:1552242012663586866> ~180 Gems',
                '• Complete **6** Trade/Supply Quests ➔ **100x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup, **150,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~420 Gems',
                '• Complete **10** Trade/Supply Quests ➔ **200x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup, **300,000x** <:stone:1552248885311832064> Stone\n└ <:gem:1552242012663586866> ~1,400 Gems'
            ]
        }],
        'rewards': []
    },
    'timeless': {
        'id': 'timeless',
        'name': 'Timeless',
        'description': 'Endure through the ages and conquer timeless challenges!',
        'duration': 3,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': None,
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [],
        'informations': [],
        'details_lines': [
            'Demonstrate endurance and superior strategy to leave your mark across history.'
        ],
        'tasks': [{
            'title': 'Timeless Trials',
            'description': None,
            'lines': [
                '• Clear trial levels or defeat elite forces ➔ **100x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~350 Gems',
                '• Clear advanced trial milestones ➔ **200x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,300 Gems'
            ]
        }],
        'rewards': [{
            'title': 'Timeless Rankings',
            'description': None,
            'lines': [
                '• **1** ➔ **1,000x** <:gem:1552242012663586866> Gem, **10x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **1,200min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~13,200 Gems',
                '• **2-3** ➔ **700x** <:gem:1552242012663586866> Gem, **7x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **900min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~9,200 Gems',
                '• **4-10** ➔ **500x** <:gem:1552242012663586866> Gem, **5x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **600min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~6,500 Gems'
            ]
        }]
    },
    'unbreakable-will': {
        'id': 'unbreakable-will',
        'name': 'Unbreakable Will',
        'description': 'Show your unbreakable resolve in the face of daunting adversity!',
        'duration': 3,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': None,
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [],
        'informations': [],
        'details_lines': [
            'Push your limits, defend your territory, and conquer heavy resistance to prove your iron will.'
        ],
        'tasks': [{
            'title': 'Resolve Tasks',
            'description': None,
            'lines': [
                '• Overcome heavy combat resistance or defensive goals ➔ **100x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~350 Gems',
                '• Achieve ultimate willpower milestone ➔ **300x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **180m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,400 Gems'
            ]
        }],
        'rewards': []
    },
'united_mind': {
        'id': 'united_mind',
        'name': 'United Mind',
        'description': 'Unite your minds and push forward together!',
        'duration': 3,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': None,
        'disclaimer': 'This is a step-by-step task line. You must complete the previous step to unlock the next one.',
        'tips': [],
        'informations': [],
        'details_lines': [
            'Coordinate with your allies and complete collaborative tasks to strengthen your bond and achieve shared milestones.'
        ],
        'tasks': [{
            'title': 'United Tasks',
            'description': None,
            'lines': [
                '• Complete collaborative alliance actions ➔ **50x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **30m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~135 Gems',
                '• Reach joint advancement goals ➔ **100x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~350 Gems',
                '• Achieve ultimate synchronization milestone ➔ **200x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,300 Gems'
            ]
        }],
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
            'title': 'Ranking Rewards',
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
    'vault-of-murong': {
        'id': 'vault-of-murong',
        'name': 'Vault of Murong / Vault',
        'description': 'Battle for control of the Vaults of Murong, ancient fortresses concealed by Murong, the Shattered Skulls\' King.',
        'duration': 1,
        'repeat': 'Unregularly',
        'start_date': None,
        'seed_start_date': None,
        'image': None,
        'disclaimer': 'Beta event. Schedule and rewards may change between servers.',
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
        'name': "Murong's Grand Melee / MGM",
        'description': 'A cross-server War event that pits top alliances from different servers against each other, replacing the Vault of Murong on mature servers.',
        'duration': 1,
        'repeat': 14,
        'start_date': None,
        'seed_start_date': None,
        'image': None,
        'disclaimer': 'Beta event. Schedule and rewards may change between servers.',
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
                '• Log in for **1 Day** ➔ **100x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,350 Gems',
                '• Log in for **3 Days** ➔ **200x** <:gem:1552242012663586866> Gem, **3x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **180m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~4,050 Gems',
                '• Log in for **7 Days** ➔ **500x** <:gem:1552242012663586866> Gem, **5x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **300m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~7,500 Gems'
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
            'title': 'Combat Objectives',
            'description': None,
            'lines': [
                '• Defeat **5** Enemy Targets ➔ **50x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **30m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~135 Gems',
                '• Defeat **15** Enemy Targets ➔ **100x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~350 Gems',
                '• Defeat **30** Enemy Targets ➔ **200x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,300 Gems'
            ]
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
            'title': 'Exploration Tasks',
            'description': None,
            'lines': [
                '• Expand territory or complete new world steps (Tier **1**) ➔ **100x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **60m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~200 Gems',
                '• Expand territory or complete new world steps (Tier **2**) ➔ **200x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **120m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~500 Gems',
                '• Expand territory or complete new world steps (Tier **3**) ➔ **300x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **180m** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,500 Gems'
            ]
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
        'tips': [
            'Prepare your researches (Stage I), recruitments (Stage II) and constructions (Stage IV) in advance so you can immediately start earning points once the event begins.',
            'During the first three days, the [Wheel of Fate](wheel-of-fate) event is available and can provide up to 15M points, which are otherwise difficult to obtain. For highly competitive players, this is a must-buy.',
            'The event is usually very competitive. Budget and free-to-play players should aim for at least Rank 50, which rewards 5 Spirit Shards. Reaching this milestone in two events is enough to unlock the hero.',
            'Even after the event ends, the hero can still be obtained later through *Daily Deals* in the shop. Missing the event will not permanently lock you out of acquiring the hero.',
            "Cross-server TGL's activity varies quite a lot as each of the 4 server on your server-pool gets the new hero cycle on different times. If obtaining the hero immediately is not a priority, consider keeping track of which TGL is the least active one."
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
                    '• Gather **100,000** Resources from the Field ➔ **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **50,000x** <:cab:1552248868576698368> Food, **50,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~250 Gems',
                    '• Gather **300,000** Resources from the Field ➔ **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **100,000x** <:cab:1552248868576698368> Food, **100,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~750 Gems',
                    '• Gather **500,000** Resources from the Field ➔ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **150,000x** <:cab:1552248868576698368> Food, **150,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~1,050 Gems',
                    '• Increase your Power by **30,000** with Research and Bender Recruitment ➔ **50x** <:gem:1552242012663586866> Gem, **1x** <:RareSpiritBadge:1552240841471295589> Rare Spirit Badge, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **5min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~195 Gems',
                    '• Increase your Power by **60,000** with Research and Bender Recruitment ➔ **100x** <:gem:1552242012663586866> Gem, **1x** <:RareSpiritBadge:1552240841471295589> Rare Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **60min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~700 Gems',
                    '• Increase your Power by **90,000** with Research and Bender Recruitment ➔ **200x** <:gem:1552242012663586866> Gem, **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **120min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,520 Gems'
                ]
            },
            {
                'title': 'Stage 2: Recruitment',
                'description': '🏆 **Recruit Benders (pts per bender):** T1 25, T2 50, T3 75, T4 100, T5 150, T6 350, T7 700\n🏆 **Spin WoF:** 150,000pts per ticket',
                'lines': [
                    '• Recruit **1,000** Tier 2 or Higher Benders ➔ **30x** <:gem:1552242012663586866> Gem, **1x** <:RareSpiritBadge:1552240841471295589> Rare Spirit Badge, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **25min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~195 Gems',
                    '• Recruit **3,000** Tier 2 or Higher Benders ➔ **60x** <:gem:1552242012663586866> Gem, **1x** <:RareSpiritBadge:1552240841471295589> Rare Spirit Badge, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **50min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~250 Gems',
                    '• Recruit **6,000** Tier 2 or Higher Benders ➔ **90x** <:gem:1552242012663586866> Gem, **1x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **75min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~515 Gems',
                    '• Recruit **12,000** Tier 2 or Higher Benders ➔ **120x** <:gem:1552242012663586866> Gem, **1x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **60min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~930 Gems',
                    '• Recruit **18,000** Tier 2 or Higher Benders ➔ **150x** <:gem:1552242012663586866> Gem, **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **180min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,530 Gems',
                    '• Recruit **25,000** Tier 2 or Higher Benders ➔ **200x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **300min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~2,000 Gems'
                ]
            },
            {
                'title': 'Stage 3: Hero Growth',
                'description': '🏆 **Use Scrolls:** <:SilverParchment:1552249257334145044> Silver 750pts, <:GoldenParchment:1552241998931427349> Golden 1,500pts\n🏆 **Upgrade Heroes (Shard/Badge):** <:RareSpiritBadge:1552240841471295589> Rare 250pts, <:EpicSpiritBadge:1552240858500440104> Epic 1,250pts, <:LegendarySpiritBadge:1552240437727731826> Legendary 50,000pts\n🏆 **Spin WoF:** 150,000pts per ticket',
                'lines': [
                    '• Use **10** Silver Scrolls ➔ **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **5x** <:SilverParchment:1552249257334145044> Silver Scroll, **1x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **60min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~615 Gems',
                    '• Use **10** Golden Scrolls ➔ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **120min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~2,895 Gems',
                    '• Level Up **1** Hero Skill ➔ **1x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **1x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **60min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~415 Gems',
                    '• Level Up **3** Hero Skills ➔ **3x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **120min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,395 Gems',
                    '• Rank Up **1** Hero ➔ **3x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **1x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **60min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~315 Gems',
                    '• Rank Up **3** Heros ➔ **3x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **120min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,395 Gems'
                ]
            },
            {
                'title': "Stage 4: Defeat Shattered Skulls / Destroy Fortresses / Construction / Bender Recruitment",
                'description': '🏆 **Defeat Shattered Skulls:** Lv1-5 1,500pts, Lv6-10 1,800pts, Lv11-15 2,100pts, Lv16-20 2,400pts, Lv21-25 2,700pts, Lv26-30 3,000pts, Lv31-35 3,300pts, Lv36-40 3,600pts\n🏆 **Defeat Fortresses:** Lv1 10,000pts, Lv2 12,000pts, Lv3 14,000pts, Lv4 16,000pts, Lv5 18,000pts, Lv6 20,000pts, Lv7 22,000pts, Lv8 24,000pts\n🏆 **Upgrade Buildings/Recruit Benders:** 25pts per 1 power increase',
                'lines': [
                    '• Defeat **10** Shattered Skulls ➔ **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **1x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **1x** 🤝 Seal of Solidarity\n└ <:gem:1552242012663586866> ~165 Gems',
                    '• Defeat **20** Shattered Skulls ➔ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **3x** 🤝 Seal of Solidarity\n└ <:gem:1552242012663586866> ~805 Gems',
                    "• Destroy **2** Shattered Skulls' Fortresses ➔ **1x** <:RareSpiritBadge:1552240841471295589> Rare Spirit Badge, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **1x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **2x** 🤝 Seal of Solidarity\n└ <:gem:1552242012663586866> ~165 Gems",
                    "• Destroy **4** Shattered Skulls' Fortresses ➔ **1x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **5x** 🤝 Seal of Solidarity\n└ <:gem:1552242012663586866> ~825 Gems",
                    '• Increase Power by **30,000** with Construction and Bender Recruitment ➔ **50x** <:gem:1552242012663586866> Gem, **3x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **60min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~960 Gems',
                    '• Increase Power by **60,000** with Construction and Bender Recruitment ➔ **100x** <:gem:1552242012663586866> Gem, **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **120min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,420 Gems'
                ]
            },
            {
                'title': 'Stage 5: Increase Total Combat Power',
                'description': '🏆 Upgrade buildings, do research, level up your companion, and recruit benders for overall power increase: 20pts per 1 power increase (Hero Power Excluded)',
                'lines': [
                    '• Increase Power by **40,000**\\*\\* ➔ **50x** <:gem:1552242012663586866> Gem, **1x** <:RareSpiritBadge:1552240841471295589> Rare Spirit Badge, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **25min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~215 Gems',
                    '• Increase Power by **80,000**\\*\\* ➔ **100x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **50min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~300 Gems',
                    '• Increase Power by **120,000**\\*\\* ➔ **150x** <:gem:1552242012663586866> Gem, **1x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **75min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~975 Gems',
                    '• Increase Power by **180,000**\\*\\* ➔ **200x** <:gem:1552242012663586866> Gem, **1x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **120min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,070 Gems',
                    '• Increase Power by **240,000**\\*\\* ➔ **250x** <:gem:1552242012663586866> Gem, **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **360min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,810 Gems',
                    '• Increase Power by **300,000**\\*\\* ➔ **300x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **300min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~2,100 Gems'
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
        'tips': [
            'Prepare your researches (Stage I), recruitments (Stage II) and constructions (Stage IV) in advance so you can immediately start earning points once the event begins.',
            'During the first three days, the [Wheel of Fate](wheel-of-fate) event is available and can provide up to 15M points, which are otherwise difficult to obtain. For highly competitive players, this is a must-buy.',
            'The event is usually very competitive. Budget and free-to-play players should aim for at least Rank 50, which rewards 5 Spirit Shards. Reaching this milestone in two events is enough to unlock the hero.',
            'Even after the event ends, the hero can still be obtained later through *Daily Deals* in the shop. Missing the event will not permanently lock you out of acquiring the hero.',
            'The first TGL after the start of a new cycle is typically the most competitive, as many players compete to max shards for newly released heroes. If obtaining the hero immediately is not a priority, consider skipping the first TGL and competing in the second or third instead.',
            '**For newer servers only**: save all Hero Spirit Shards and Scrolls for Stage III.'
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
                    '• Gather **100,000** Resources from the Field ➔ **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **50,000x** <:cab:1552248868576698368> Food, **50,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~250 Gems',
                    '• Gather **300,000** Resources from the Field ➔ **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **100,000x** <:cab:1552248868576698368> Food, **100,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~750 Gems',
                    '• Gather **500,000** Resources from the Field ➔ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **150,000x** <:cab:1552248868576698368> Food, **150,000x** <:wood:1552248876176637993> Wood\n└ <:gem:1552242012663586866> ~1,050 Gems',
                    '• Increase your Power by **30,000** with Research and Bender Recruitment ➔ **50x** <:gem:1552242012663586866> Gem, **1x** <:RareSpiritBadge:1552240841471295589> Rare Spirit Badge, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **5min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~195 Gems',
                    '• Increase your Power by **60,000** with Research and Bender Recruitment ➔ **100x** <:gem:1552242012663586866> Gem, **1x** <:RareSpiritBadge:1552240841471295589> Rare Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **60min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~700 Gems',
                    '• Increase your Power by **90,000** with Research and Bender Recruitment ➔ **200x** <:gem:1552242012663586866> Gem, **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **120min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,520 Gems'
                ]
            },
            {
                'title': 'Stage 2: Recruitment',
                'description': '🏆 **Recruit Benders (pts per bender):** T1 25, T2 50, T3 75, T4 100, T5 150, T6 350, T7 700\n🏆 **Spin WoF:** 150,000pts per ticket',
                'lines': [
                    '• Recruit **1,000** Tier 2 or Higher Benders ➔ **30x** <:gem:1552242012663586866> Gem, **1x** <:RareSpiritBadge:1552240841471295589> Rare Spirit Badge, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **25min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~195 Gems',
                    '• Recruit **3,000** Tier 2 or Higher Benders ➔ **60x** <:gem:1552242012663586866> Gem, **1x** <:RareSpiritBadge:1552240841471295589> Rare Spirit Badge, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **50min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~250 Gems',
                    '• Recruit **6,000** Tier 2 or Higher Benders ➔ **90x** <:gem:1552242012663586866> Gem, **1x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **75min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~515 Gems',
                    '• Recruit **12,000** Tier 2 or Higher Benders ➔ **120x** <:gem:1552242012663586866> Gem, **1x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **60min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~930 Gems',
                    '• Recruit **18,000** Tier 2 or Higher Benders ➔ **150x** <:gem:1552242012663586866> Gem, **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **180min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,530 Gems',
                    '• Recruit **25,000** Tier 2 or Higher Benders ➔ **200x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **300min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~2,000 Gems'
                ]
            },
            {
                'title': 'Stage 3: Hero Growth',
                'description': '🏆 **Use Scrolls:** <:SilverParchment:1552249257334145044> Silver 750pts, <:GoldenParchment:1552241998931427349> Golden 1,500pts\n🏆 **Upgrade Heroes (Shard/Badge):** <:RareSpiritBadge:1552240841471295589> Rare 250pts, <:EpicSpiritBadge:1552240858500440104> Epic 1,250pts, <:LegendarySpiritBadge:1552240437727731826> Legendary 50,000pts\n🏆 **Spin WoF:** 150,000pts per ticket',
                'lines': [
                    '• Use **10** Silver Scrolls ➔ **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **5x** <:SilverParchment:1552249257334145044> Silver Scroll, **1x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **60min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~615 Gems',
                    '• Use **10** Golden Scrolls ➔ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **5x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **120min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~2,895 Gems',
                    '• Level Up **1** Hero Skill ➔ **1x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **1x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **60min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~415 Gems',
                    '• Level Up **3** Hero Skills ➔ **3x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **120min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,395 Gems',
                    '• Rank Up **1** Hero ➔ **3x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **1x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **60min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~315 Gems',
                    '• Rank Up **3** Heros ➔ **3x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **120min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,395 Gems'
                ]
            },
            {
                'title': "Stage 4: Defeat Shattered Skulls / Destroy Fortresses / Construction / Bender Recruitment",
                'description': '🏆 **Defeat Shattered Skulls:** Lv1-5 1,500pts, Lv6-10 1,800pts, Lv11-15 2,100pts, Lv16-20 2,400pts, Lv21-25 2,700pts, Lv26-30 3,000pts, Lv31-35 3,300pts, Lv36-40 3,600pts\n🏆 **Defeat Fortresses:** Lv1 10,000pts, Lv2 12,000pts, Lv3 14,000pts, Lv4 16,000pts, Lv5 18,000pts, Lv6 20,000pts, Lv7 22,000pts, Lv8 24,000pts\n🏆 **Upgrade Buildings/Recruit Benders:** 25pts per 1 power increase',
                'lines': [
                    '• Defeat **10** Shattered Skulls ➔ **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **1x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **1x** 🤝 Seal of Solidarity\n└ <:gem:1552242012663586866> ~165 Gems',
                    '• Defeat **20** Shattered Skulls ➔ **1x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **3x** 🤝 Seal of Solidarity\n└ <:gem:1552242012663586866> ~805 Gems',
                    "• Destroy **2** Shattered Skulls' Fortresses ➔ **1x** <:RareSpiritBadge:1552240841471295589> Rare Spirit Badge, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **1x** <:XP:1552249667977478174> Book of Experience (1,000 Exp), **2x** 🤝 Seal of Solidarity\n└ <:gem:1552242012663586866> ~165 Gems",
                    "• Destroy **4** Shattered Skulls' Fortresses ➔ **1x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **1x** <:XP:1552249667977478174> Book of Experience (5,000 Exp), **5x** 🤝 Seal of Solidarity\n└ <:gem:1552242012663586866> ~825 Gems",
                    '• Increase Power by **30,000** with Construction and Bender Recruitment ➔ **50x** <:gem:1552242012663586866> Gem, **3x** <:SpiritFragment:1552242006871376002> Epic Spirit Shard, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **60min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~960 Gems',
                    '• Increase Power by **60,000** with Construction and Bender Recruitment ➔ **100x** <:gem:1552242012663586866> Gem, **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **120min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,420 Gems'
                ]
            },
            {
                'title': 'Stage 5: Increase Total Combat Power',
                'description': '🏆 Upgrade buildings, do research, level up your companion, and recruit benders for overall power increase: 20pts per 1 power increase (Hero Power Excluded)',
                'lines': [
                    '• Increase Power by **40,000**\\*\\* ➔ **50x** <:gem:1552242012663586866> Gem, **1x** <:RareSpiritBadge:1552240841471295589> Rare Spirit Badge, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **25min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~215 Gems',
                    '• Increase Power by **80,000**\\*\\* ➔ **100x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Rare Spirit Shard, **1x** <:SilverParchment:1552249257334145044> Silver Scroll, **50min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~300 Gems',
                    '• Increase Power by **120,000**\\*\\* ➔ **150x** <:gem:1552242012663586866> Gem, **1x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **75min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~975 Gems',
                    '• Increase Power by **180,000**\\*\\* ➔ **200x** <:gem:1552242012663586866> Gem, **1x** <:EpicSpiritBadge:1552240858500440104> Epic Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **120min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,070 Gems',
                    '• Increase Power by **240,000**\\*\\* ➔ **250x** <:gem:1552242012663586866> Gem, **1x** <:LegendarySpiritBadge:1552240437727731826> Legendary Spirit Badge, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **360min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~1,810 Gems',
                    '• Increase Power by **300,000**\\*\\* ➔ **300x** <:gem:1552242012663586866> Gem, **1x** <:SpiritFragment:1552242006871376002> Legendary Spirit Shard, **1x** <:GoldenParchment:1552241998931427349> Golden Scroll, **300min** <:Accelerator:1552248439260315729> Speedup\n└ <:gem:1552242012663586866> ~2,100 Gems'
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