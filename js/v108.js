/*! 꼬마일레븐 FC v108 — 시작 국가 프리셋(16개국).

    창단식 첫 단계에서 나라를 고르면 그 나라의 1·2부 리그(39개 구단)와
    선수 이름 풀(성 40여 · 이름 60여)이 새로 만들어진다. 우리 구단은 2부에서 출발한다.

    · 실존 프로 구단명·실존 선수명은 쓰지 않는다. 도시 이름 + 창작 마스코트 단어로 만든
      '가상 구단'이고, 선수는 그 나라에서 흔한 성·이름 조합을 무작위로 붙인다.
    · 한국(KR)은 data.js 의 기존 리그·이름 풀을 그대로 쓴다(기존 세이브·기존 구단 유지).
    · 세이브에는 st.country 하나만 남는다. 없으면 KR 로 읽는다(v104 이하 세이브 호환).

    로드 순서: data.js → i18n.js → i18n-dict.js → pvp.js → v108.js → v107.js → match.js → game.js */
(function (global) {
  'use strict';

  var DS = global.DS || (global.DS = {});
  var C = DS.Country = DS.Country || {};

  /* ── 창작 마스코트(구단 애칭) — 어느 나라에도 그대로 쓸 수 있는 추상·자연어 ── */
  var MASCOT = ['Comets', 'Orbit', 'Vertex', 'Cobalt', 'Harbor', 'Summit', 'Ember', 'Nimbus',
    'Tide', 'Quarry', 'Beacon', 'Aurora', 'Prism', 'Sable', 'Cedar', 'Lantern', 'Meridian',
    'Granite', 'Sparrow', 'Willow', 'Copper', 'Marble', 'Zenith', 'Halcyon', 'Rook', 'Onyx',
    'Lynx', 'Atlas', 'Corvus', 'Tundra', 'Mesa', 'Cinder', 'Delta', 'Fathom', 'Iris', 'Juniper',
    'Kite', 'Lumen', 'Moss', 'Northwind', 'Opal', 'Pine', 'Quartz', 'Raven', 'Solstice', 'Thistle'];

  var KIT = [
    { shirt: '#2f5fa8', shorts: '#f0e6cc', trim: '#a8c4f0' }, { shirt: '#a82020', shorts: '#221e3d', trim: '#f0a8a8' },
    { shirt: '#2f7a55', shorts: '#1b2a20', trim: '#c9f0cf' }, { shirt: '#b8461e', shorts: '#1a1512', trim: '#ffd0a0' },
    { shirt: '#41368a', shorts: '#221e3d', trim: '#cfd0f5' }, { shirt: '#c8a83a', shorts: '#1d2418', trim: '#fff0b8' },
    { shirt: '#1f6f9e', shorts: '#0e1e28', trim: '#a8e2ff' }, { shirt: '#8a2f3f', shorts: '#f2e8d2', trim: '#ffc8cf' },
    { shirt: '#6a34c0', shorts: '#241634', trim: '#dcc8f8' }, { shirt: '#1b7f88', shorts: '#12241c', trim: '#b0eef2' },
    { shirt: '#4a4f7a', shorts: '#1a1c2c', trim: '#c8ccf0' }, { shirt: '#d08a1e', shorts: '#1b2a20', trim: '#ffe3a8' },
    { shirt: '#2f8f62', shorts: '#12241c', trim: '#b6f0cf' }, { shirt: '#7a4b2a', shorts: '#f2e8d2', trim: '#e8c9a0' },
    { shirt: '#c03a76', shorts: '#1d1520', trim: '#ffc8e0' }, { shirt: '#2b2b2b', shorts: '#e8e0cc', trim: '#c0c0c0' }
  ];
  var EMB = ['flame', 'star', 'bolt', 'crown', 'ball', 'wave', 'claw', 'moon'];

  function mulberry(seed) {
    var a = seed >>> 0;
    return function () {
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  /* ───────────────────────── 16개국 정의 ─────────────────────────
     cities   : 구단 연고지(도시) 이름 — 20곳 이상
     surnames : 성, givens: 이름
     lang     : 이 나라를 고르면 함께 추천하는 UI 언어(유럽 비영어권은 en 폴백) */
  var LIST = [
    {
      code: 'KR', flag: '🇰🇷', lang: 'ko',
      name: { ko: '대한민국', en: 'South Korea', ja: '韓国', 'zh-TW': '韓國', vi: 'Hàn Quốc', es: 'Corea del Sur', pt: 'Coreia do Sul' },
      league: { ko: 'K리그', en: 'K League' }
    },
    {
      code: 'JP', flag: '🇯🇵', lang: 'ja',
      name: { ko: '일본', en: 'Japan', ja: '日本', 'zh-TW': '日本', vi: 'Nhật Bản', es: 'Japón', pt: 'Japão' },
      cities: ['Tokyo', 'Osaka', 'Yokohama', 'Nagoya', 'Sapporo', 'Fukuoka', 'Kobe', 'Kyoto', 'Sendai', 'Hiroshima',
        'Saitama', 'Chiba', 'Kawasaki', 'Niigata', 'Shizuoka', 'Kanazawa', 'Okayama', 'Kumamoto', 'Kagoshima', 'Matsuyama',
        'Utsunomiya', 'Toyama', 'Nara', 'Oita'],
      surnames: ['Sato', 'Suzuki', 'Takahashi', 'Tanaka', 'Watanabe', 'Ito', 'Yamamoto', 'Nakamura', 'Kobayashi', 'Kato',
        'Yoshida', 'Yamada', 'Sasaki', 'Yamaguchi', 'Matsumoto', 'Inoue', 'Kimura', 'Hayashi', 'Shimizu', 'Saito',
        'Mori', 'Abe', 'Ikeda', 'Hashimoto', 'Ishikawa', 'Ogawa', 'Fujita', 'Okada', 'Maeda', 'Nakagawa'],
      givens: ['Haruto', 'Yuto', 'Sota', 'Ren', 'Riku', 'Kaito', 'Hinata', 'Yuki', 'Daiki', 'Takumi',
        'Kenta', 'Sho', 'Ryota', 'Kazuki', 'Naoki', 'Tsubasa', 'Hayato', 'Minato', 'Itsuki', 'Aoi',
        'Kai', 'Jun', 'Shota', 'Takaya', 'Ryo', 'Yuma', 'Kosuke', 'Tatsuya', 'Koki', 'Reo']
    },
    {
      code: 'TW', flag: '🇹🇼', lang: 'zh-TW',
      name: { ko: '대만', en: 'Taiwan', ja: '台湾', 'zh-TW': '台灣', vi: 'Đài Loan', es: 'Taiwán', pt: 'Taiwan' },
      cities: ['Taipei', 'Kaohsiung', 'Taichung', 'Tainan', 'Taoyuan', 'Hsinchu', 'Keelung', 'Chiayi', 'Changhua', 'Pingtung',
        'Hualien', 'Taitung', 'Yilan', 'Miaoli', 'Yunlin', 'Nantou', 'Penghu', 'Kinmen', 'Banqiao', 'Zhongli',
        'Fengshan', 'Douliu', 'Toufen', 'Luodong'],
      surnames: ['Chen', 'Lin', 'Huang', 'Chang', 'Lee', 'Wang', 'Wu', 'Liu', 'Tsai', 'Yang',
        'Hsu', 'Cheng', 'Hsieh', 'Hung', 'Chou', 'Tseng', 'Chiu', 'Liao', 'Lai', 'Chiang',
        'Yeh', 'Su', 'Ho', 'Hsiao', 'Kuo', 'Pai'],
      givens: ['Wei-Lin', 'Chia-Hao', 'Yu-Ting', 'Cheng-En', 'Po-Han', 'Hsin-Yi', 'Jun-Jie', 'Yi-Chen', 'Ming-Hsuan', 'Tzu-Hao',
        'Kuan-Ting', 'Yu-Hsuan', 'Bo-Wei', 'Chih-Wei', 'Hsuan-Yu', 'En-Tzu', 'Pin-Yen', 'Jia-Wei', 'Chun-Hao', 'Yi-Hsiang',
        'Meng-Che', 'Shih-Hao', 'Wei-Cheng', 'Yao-Ting']
    },
    {
      code: 'HK', flag: '🇭🇰', lang: 'zh-TW',
      name: { ko: '홍콩', en: 'Hong Kong', ja: '香港', 'zh-TW': '香港', vi: 'Hồng Kông', es: 'Hong Kong', pt: 'Hong Kong' },
      cities: ['Hong Kong', 'Kowloon', 'Tsuen Wan', 'Sha Tin', 'Tuen Mun', 'Yuen Long', 'Tai Po', 'Ma On Shan', 'Kwai Chung', 'Tsung Kwan O',
        'Aberdeen', 'Causeway Bay', 'Mong Kok', 'Stanley', 'Cheung Chau', 'Lantau', 'Sai Kung', 'Fanling', 'Sheung Shui', 'Tsing Yi',
        'Wong Tai Sin', 'Kwun Tong', 'Tin Shui Wai', 'Lamma'],
      surnames: ['Chan', 'Cheung', 'Wong', 'Lam', 'Leung', 'Ho', 'Ng', 'Lau', 'Tsang', 'Yeung',
        'Kwok', 'Tang', 'Chow', 'Yip', 'Fung', 'Mak', 'Chu', 'Sze', 'Poon', 'Yau'],
      givens: ['Ka-Ho', 'Chun-Yin', 'Wing-Kei', 'Ho-Yin', 'Tsz-Kit', 'Man-Hei', 'Lok-Yan', 'Chi-Wai', 'Ka-Lok', 'Wai-Hung',
        'Tsun-Hei', 'Hoi-Lam', 'Chun-Hei', 'Yat-Long', 'Ka-Chun', 'Sui-Fung', 'Wing-Yan', 'Ho-Fung', 'Tsz-Chun', 'Long-Hin']
    },
    {
      code: 'VN', flag: '🇻🇳', lang: 'vi',
      name: { ko: '베트남', en: 'Vietnam', ja: 'ベトナム', 'zh-TW': '越南', vi: 'Việt Nam', es: 'Vietnam', pt: 'Vietnã' },
      cities: ['Hanoi', 'Ho Chi Minh', 'Da Nang', 'Hai Phong', 'Can Tho', 'Hue', 'Nha Trang', 'Vung Tau', 'Bien Hoa', 'Quy Nhon',
        'Da Lat', 'Buon Ma Thuot', 'Vinh', 'Thanh Hoa', 'Nam Dinh', 'Ha Long', 'Thai Nguyen', 'My Tho', 'Pleiku', 'Rach Gia',
        'Cao Lanh', 'Long Xuyen', 'Phan Thiet', 'Hoi An'],
      surnames: ['Nguyen', 'Tran', 'Le', 'Pham', 'Hoang', 'Phan', 'Vu', 'Dang', 'Bui', 'Do',
        'Ho', 'Ngo', 'Duong', 'Ly', 'Dinh', 'Truong', 'Lam', 'Mai', 'Cao', 'Ta'],
      givens: ['Minh', 'Huy', 'Tuan', 'Dung', 'Phuc', 'Quang', 'Nam', 'Long', 'Anh', 'Duc',
        'Khoa', 'Thai', 'Hieu', 'Son', 'Tung', 'Bao', 'Cuong', 'Hai', 'Khang', 'Linh',
        'Manh', 'Phong', 'Tai', 'Trung', 'Viet', 'Vinh']
    },
    {
      code: 'EN', flag: '🏴󠁧󠁢󠁥󠁮󠁧󠁿', lang: 'en',
      name: { ko: '잉글랜드', en: 'England', ja: 'イングランド', 'zh-TW': '英格蘭', vi: 'Anh', es: 'Inglaterra', pt: 'Inglaterra' },
      cities: ['London', 'Manchester', 'Liverpool', 'Leeds', 'Sheffield', 'Birmingham', 'Bristol', 'Newcastle', 'Nottingham', 'Leicester',
        'Southampton', 'Brighton', 'Coventry', 'Hull', 'Preston', 'Blackburn', 'Derby', 'Stoke', 'Norwich', 'Ipswich',
        'Oxford', 'Cambridge', 'York', 'Exeter'],
      surnames: ['Smith', 'Taylor', 'Walker', 'Wright', 'Bennett', 'Hughes', 'Foster', 'Chapman', 'Dawson', 'Ellis',
        'Harper', 'Lawson', 'Marsh', 'Pearson', 'Reid', 'Sharpe', 'Turner', 'Ward', 'Webb', 'Yates',
        'Ashworth', 'Bramley', 'Corbett', 'Dunn', 'Hale', 'Kendall'],
      givens: ['Jack', 'Oliver', 'Harry', 'Charlie', 'George', 'Alfie', 'Lewis', 'Callum', 'Jamie', 'Ryan',
        'Ethan', 'Liam', 'Mason', 'Tyler', 'Reece', 'Kieran', 'Declan', 'Owen', 'Nathan', 'Joel',
        'Elliot', 'Toby', 'Rory', 'Sam', 'Freddie', 'Archie']
    },
    {
      code: 'US', flag: '🇺🇸', lang: 'en',
      name: { ko: '미국', en: 'United States', ja: 'アメリカ', 'zh-TW': '美國', vi: 'Hoa Kỳ', es: 'Estados Unidos', pt: 'Estados Unidos' },
      cities: ['New York', 'Los Angeles', 'Chicago', 'Houston', 'Seattle', 'Denver', 'Boston', 'Atlanta', 'Dallas', 'Miami',
        'Philadelphia', 'Phoenix', 'Portland', 'San Diego', 'Austin', 'Nashville', 'Detroit', 'Cleveland', 'Kansas City', 'Salt Lake',
        'Sacramento', 'Columbus', 'Charlotte', 'Tampa'],
      surnames: ['Miller', 'Brooks', 'Carter', 'Hayes', 'Foster', 'Reed', 'Coleman', 'Griffin', 'Harper', 'Jennings',
        'Lawson', 'Mercer', 'Nichols', 'Powell', 'Quinn', 'Ramsey', 'Sanders', 'Vaughn', 'Walsh', 'Whitaker',
        'Barrett', 'Delaney', 'Ellis', 'Fischer', 'Holloway', 'Preston'],
      givens: ['Jason', 'Marcus', 'Devin', 'Ethan', 'Caleb', 'Jordan', 'Austin', 'Tyler', 'Bryce', 'Cole',
        'Damon', 'Elijah', 'Grant', 'Isaiah', 'Jalen', 'Kobe', 'Landon', 'Mason', 'Nolan', 'Trevor',
        'Wesley', 'Andre', 'Cameron', 'Miles', 'Reid', 'Spencer']
    },
    {
      code: 'ES', flag: '🇪🇸', lang: 'es',
      name: { ko: '스페인', en: 'Spain', ja: 'スペイン', 'zh-TW': '西班牙', vi: 'Tây Ban Nha', es: 'España', pt: 'Espanha' },
      cities: ['Madrid', 'Barcelona', 'Valencia', 'Sevilla', 'Bilbao', 'Zaragoza', 'Málaga', 'Murcia', 'Valladolid', 'Vigo',
        'Gijón', 'Alicante', 'Granada', 'Pamplona', 'Santander', 'Oviedo', 'Salamanca', 'Cádiz', 'Córdoba', 'Toledo',
        'Almería', 'Burgos', 'León', 'Huelva'],
      surnames: ['García', 'Martínez', 'López', 'Sánchez', 'Romero', 'Navarro', 'Torres', 'Ruiz', 'Molina', 'Ortega',
        'Delgado', 'Castro', 'Rubio', 'Serrano', 'Blanco', 'Prieto', 'Hidalgo', 'Cano', 'Aguilar', 'Herrera',
        'Vega', 'Reyes', 'Campos', 'Santos'],
      givens: ['Álvaro', 'Sergio', 'Pablo', 'Iván', 'Rubén', 'Marcos', 'Adrián', 'Diego', 'Javier', 'Carlos',
        'Mario', 'Hugo', 'Raúl', 'Bruno', 'Óscar', 'Andrés', 'Jorge', 'Lucas', 'Martín', 'Nacho',
        'Aitor', 'Iker', 'Gonzalo', 'Rodrigo']
    },
    {
      code: 'BR', flag: '🇧🇷', lang: 'pt',
      name: { ko: '브라질', en: 'Brazil', ja: 'ブラジル', 'zh-TW': '巴西', vi: 'Brazil', es: 'Brasil', pt: 'Brasil' },
      cities: ['São Paulo', 'Rio de Janeiro', 'Belo Horizonte', 'Porto Alegre', 'Curitiba', 'Salvador', 'Recife', 'Fortaleza', 'Brasília', 'Goiânia',
        'Campinas', 'Santos', 'Florianópolis', 'Manaus', 'Belém', 'Vitória', 'Natal', 'Maceió', 'Cuiabá', 'Londrina',
        'Juiz de Fora', 'Caxias', 'Pelotas', 'Joinville'],
      surnames: ['Silva', 'Souza', 'Oliveira', 'Santos', 'Pereira', 'Costa', 'Almeida', 'Nascimento', 'Lima', 'Araújo',
        'Ribeiro', 'Carvalho', 'Gomes', 'Martins', 'Rocha', 'Dias', 'Cardoso', 'Teixeira', 'Moreira', 'Barreto',
        'Farias', 'Melo', 'Pinto', 'Freitas'],
      givens: ['João', 'Lucas', 'Gabriel', 'Matheus', 'Rafael', 'Thiago', 'Bruno', 'Caio', 'Diego', 'Felipe',
        'Gustavo', 'Henrique', 'Igor', 'Léo', 'Murilo', 'Pedro', 'Renan', 'Vitor', 'Wesley', 'Yuri',
        'Otávio', 'Kaique', 'Erick', 'Danilo']
    },
    {
      code: 'PT', flag: '🇵🇹', lang: 'pt',
      name: { ko: '포르투갈', en: 'Portugal', ja: 'ポルトガル', 'zh-TW': '葡萄牙', vi: 'Bồ Đào Nha', es: 'Portugal', pt: 'Portugal' },
      cities: ['Lisboa', 'Porto', 'Braga', 'Coimbra', 'Faro', 'Aveiro', 'Setúbal', 'Leiria', 'Évora', 'Viseu',
        'Guimarães', 'Funchal', 'Ponta Delgada', 'Viana do Castelo', 'Chaves', 'Covilhã', 'Portimão', 'Santarém', 'Beja', 'Bragança',
        'Torres Vedras', 'Olhão', 'Amarante', 'Espinho'],
      surnames: ['Ferreira', 'Rodrigues', 'Marques', 'Pires', 'Tavares', 'Fonseca', 'Simões', 'Antunes', 'Moreira', 'Pinto',
        'Neves', 'Cunha', 'Baptista', 'Azevedo', 'Machado', 'Reis', 'Correia', 'Matos', 'Lopes', 'Cardoso',
        'Teixeira', 'Barbosa', 'Freitas', 'Ramos'],
      givens: ['Tiago', 'Rui', 'André', 'Nuno', 'Miguel', 'Duarte', 'Gonçalo', 'Bernardo', 'Fábio', 'Hugo',
        'Ivo', 'João', 'Luís', 'Martim', 'Rodrigo', 'Simão', 'Vasco', 'Xavier', 'Diogo', 'Afonso',
        'Tomás', 'Guilherme', 'Salvador', 'Lourenço']
    },
    {
      code: 'AR', flag: '🇦🇷', lang: 'es',
      name: { ko: '아르헨티나', en: 'Argentina', ja: 'アルゼンチン', 'zh-TW': '阿根廷', vi: 'Argentina', es: 'Argentina', pt: 'Argentina' },
      cities: ['Buenos Aires', 'Córdoba', 'Rosario', 'Mendoza', 'La Plata', 'Mar del Plata', 'Tucumán', 'Salta', 'Santa Fe', 'Neuquén',
        'Bahía Blanca', 'Paraná', 'Corrientes', 'Resistencia', 'Posadas', 'San Juan', 'Jujuy', 'Río Cuarto', 'Comodoro', 'Tandil',
        'Olavarría', 'Rafaela', 'Trelew', 'Bariloche'],
      surnames: ['González', 'Rodríguez', 'Fernández', 'Romero', 'Sosa', 'Benítez', 'Medina', 'Aguirre', 'Cabrera', 'Ferreyra',
        'Ledesma', 'Molina', 'Paredes', 'Quiroga', 'Ríos', 'Salas', 'Vera', 'Zamora', 'Acosta', 'Ibáñez',
        'Peralta', 'Villalba', 'Mansilla', 'Ojeda'],
      givens: ['Matías', 'Lautaro', 'Nicolás', 'Facundo', 'Santiago', 'Joaquín', 'Franco', 'Tomás', 'Bautista', 'Agustín',
        'Ramiro', 'Emiliano', 'Julián', 'Nahuel', 'Thiago', 'Valentín', 'Gonzalo', 'Bruno', 'Ezequiel', 'Leandro',
        'Máximo', 'Tobías', 'Enzo', 'Ignacio']
    },
    {
      code: 'MX', flag: '🇲🇽', lang: 'es',
      name: { ko: '멕시코', en: 'Mexico', ja: 'メキシコ', 'zh-TW': '墨西哥', vi: 'Mexico', es: 'México', pt: 'México' },
      cities: ['Ciudad de México', 'Guadalajara', 'Monterrey', 'Puebla', 'Tijuana', 'León', 'Querétaro', 'Mérida', 'Toluca', 'Juárez',
        'Torreón', 'San Luis', 'Aguascalientes', 'Culiacán', 'Hermosillo', 'Chihuahua', 'Morelia', 'Oaxaca', 'Veracruz', 'Pachuca',
        'Tampico', 'Irapuato', 'Celaya', 'Mazatlán'],
      surnames: ['Hernández', 'Ramírez', 'Flores', 'Vargas', 'Castillo', 'Jiménez', 'Morales', 'Ortiz', 'Chávez', 'Ramos',
        'Guzmán', 'Salazar', 'Domínguez', 'Rojas', 'Ibarra', 'Cervantes', 'Escobar', 'Mejía', 'Padilla', 'Fuentes',
        'Rosales', 'Trejo', 'Zúñiga', 'Arroyo'],
      givens: ['Luis', 'Diego', 'Emiliano', 'Axel', 'Brayan', 'Carlos', 'Damián', 'Eduardo', 'Fernando', 'Gael',
        'Héctor', 'Iván', 'Jesús', 'Kevin', 'Mario', 'Óscar', 'Ricardo', 'Santiago', 'Ulises', 'Víctor',
        'Adán', 'Emmanuel', 'Rodrigo', 'Bruno']
    },
    {
      code: 'FR', flag: '🇫🇷', lang: 'en',
      name: { ko: '프랑스', en: 'France', ja: 'フランス', 'zh-TW': '法國', vi: 'Pháp', es: 'Francia', pt: 'França' },
      cities: ['Paris', 'Marseille', 'Lyon', 'Toulouse', 'Nice', 'Nantes', 'Strasbourg', 'Bordeaux', 'Lille', 'Rennes',
        'Reims', 'Saint-Étienne', 'Le Havre', 'Toulon', 'Grenoble', 'Dijon', 'Angers', 'Nîmes', 'Clermont', 'Amiens',
        'Limoges', 'Tours', 'Metz', 'Brest'],
      surnames: ['Dubois', 'Lefèvre', 'Moreau', 'Girard', 'Fontaine', 'Chevalier', 'Rousseau', 'Marchand', 'Perrin', 'Blanchard',
        'Garnier', 'Vasseur', 'Renard', 'Thibault', 'Lemaire', 'Morel', 'Barbier', 'Arnaud', 'Colin', 'Roussel'],
      givens: ['Antoine', 'Julien', 'Mathieu', 'Théo', 'Lucas', 'Hugo', 'Nathan', 'Enzo', 'Maxime', 'Clément',
        'Dorian', 'Étienne', 'Gabriel', 'Léo', 'Rémi', 'Yanis', 'Baptiste', 'Corentin', 'Florian', 'Mathis',
        'Quentin', 'Romain', 'Simon', 'Valentin']
    },
    {
      code: 'DE', flag: '🇩🇪', lang: 'en',
      name: { ko: '독일', en: 'Germany', ja: 'ドイツ', 'zh-TW': '德國', vi: 'Đức', es: 'Alemania', pt: 'Alemanha' },
      cities: ['Berlin', 'Hamburg', 'München', 'Köln', 'Frankfurt', 'Stuttgart', 'Düsseldorf', 'Leipzig', 'Dortmund', 'Essen',
        'Bremen', 'Dresden', 'Hannover', 'Nürnberg', 'Duisburg', 'Bochum', 'Wuppertal', 'Bielefeld', 'Bonn', 'Münster',
        'Karlsruhe', 'Mannheim', 'Augsburg', 'Kiel'],
      surnames: ['Weber', 'Fischer', 'Hoffmann', 'Schäfer', 'Krüger', 'Wagner', 'Becker', 'Schulz', 'Neumann', 'Braun',
        'Vogel', 'Richter', 'Lorenz', 'Franke', 'Keller', 'Hartmann', 'Werner', 'Lang', 'Brandt', 'Seidel'],
      givens: ['Lukas', 'Jonas', 'Felix', 'Maximilian', 'Leon', 'Tim', 'Niklas', 'Jan', 'Erik', 'Moritz',
        'Paul', 'Tobias', 'Finn', 'Jannik', 'Florian', 'Julian', 'Marvin', 'Nico', 'Simon', 'Andreas',
        'Benedikt', 'David', 'Kilian', 'Lennart']
    },
    {
      code: 'IT', flag: '🇮🇹', lang: 'en',
      name: { ko: '이탈리아', en: 'Italy', ja: 'イタリア', 'zh-TW': '義大利', vi: 'Ý', es: 'Italia', pt: 'Itália' },
      cities: ['Roma', 'Milano', 'Napoli', 'Torino', 'Firenze', 'Bologna', 'Genova', 'Palermo', 'Bari', 'Verona',
        'Catania', 'Venezia', 'Padova', 'Bergamo', 'Brescia', 'Modena', 'Parma', 'Pisa', 'Udine', 'Lecce',
        'Cagliari', 'Perugia', 'Salerno', 'Ancona'],
      surnames: ['Rossi', 'Ferrari', 'Esposito', 'Romano', 'Colombo', 'Riccardi', 'Marino', 'Greco', 'Bruno', 'Gallo',
        'Conti', 'De Luca', 'Costa', 'Giordano', 'Mancini', 'Rizzo', 'Lombardi', 'Moretti', 'Barbieri', 'Fontana'],
      givens: ['Marco', 'Luca', 'Matteo', 'Alessio', 'Davide', 'Federico', 'Gabriele', 'Lorenzo', 'Riccardo', 'Simone',
        'Tommaso', 'Andrea', 'Diego', 'Emanuele', 'Nicolò', 'Filippo', 'Giovanni', 'Leonardo', 'Pietro', 'Stefano',
        'Alessandro', 'Cristian', 'Fabio', 'Samuele']
    },
    {
      code: 'NL', flag: '🇳🇱', lang: 'en',
      name: { ko: '네덜란드', en: 'Netherlands', ja: 'オランダ', 'zh-TW': '荷蘭', vi: 'Hà Lan', es: 'Países Bajos', pt: 'Países Baixos' },
      cities: ['Amsterdam', 'Rotterdam', 'Den Haag', 'Utrecht', 'Eindhoven', 'Groningen', 'Tilburg', 'Almere', 'Breda', 'Nijmegen',
        'Apeldoorn', 'Haarlem', 'Arnhem', 'Enschede', 'Amersfoort', 'Zaanstad', 'Den Bosch', 'Zwolle', 'Leiden', 'Maastricht',
        'Dordrecht', 'Leeuwarden', 'Delft', 'Deventer'],
      surnames: ['Bakker', 'Visser', 'Smit', 'Meijer', 'Bos', 'Vos', 'Peters', 'Hendriks', 'Van Leeuwen', 'Dekker',
        'Brouwer', 'Mulder', 'De Groot', 'Van Loon', 'De Waal', 'Kok', 'Jacobs', 'Vermeulen', 'Willems', 'Hoekstra'],
      givens: ['Daan', 'Sem', 'Lars', 'Bram', 'Thijs', 'Ruben', 'Joris', 'Sven', 'Milan', 'Niek',
        'Teun', 'Koen', 'Stijn', 'Wout', 'Jesse', 'Rik', 'Sander', 'Bas', 'Jesper', 'Robin',
        'Joost', 'Mees', 'Tijn', 'Cas']
    }
  ];
  C.LIST = LIST;
  C.MAP = {};
  for (var li = 0; li < LIST.length; li++) { C.MAP[LIST[li].code] = LIST[li]; }

  C.byCode = function (code) { return C.MAP[String(code || 'KR').toUpperCase()] || C.MAP.KR; };
  C.code = 'KR';
  C.pending = '';
  C.current = function () { return C.code; };
  C.info = function (code) { return C.byCode(code || C.code); };
  C.flag = function (code) { return C.byCode(code || C.code).flag; };
  C.name = function (code, lang) {
    var c = C.byCode(code || C.code);
    return (c.name && (c.name[lang || (DS.I18N && DS.I18N.lang) || 'ko'])) || c.name.en || c.code;
  };
  /* 나라 → 추천 UI 언어(유럽 비영어권은 en) */
  C.langOf = function (code) { return C.byCode(code).lang || 'en'; };

  /* ── 한국 원본 스냅숏(다른 나라를 골라도 언제든 되돌릴 수 있게) ── */
  var KR_TEAMS = null, KR_NAMES = null;
  function snapKR() {
    if (!KR_TEAMS) { KR_TEAMS = (DS.TEAMS || []).slice(); }
    if (!KR_NAMES) { KR_NAMES = { surname: (DS.NAMES.surname || []).slice(), given: (DS.NAMES.given || []).slice() }; }
  }

  /* ── 한 나라의 39개 구단을 만든다(결정적 — 같은 나라면 늘 같은 리그) ── */
  var CACHE = {};
  C.league = function (code) {
    code = String(code || 'KR').toUpperCase();
    if (CACHE[code]) { return CACHE[code].map(function (t) { return t; }); }
    if (code === 'KR') { snapKR(); return KR_TEAMS.slice(); }
    var c = C.byCode(code);
    if (!c.cities || !c.cities.length) { return null; }
    var rnd = mulberry(code.charCodeAt(0) * 7919 + code.charCodeAt(1) * 104729 + 88);
    var used = {}, out = [], i, city, m, name, guard;
    for (i = 0; i < 39; i++) {
      city = c.cities[i % c.cities.length];
      guard = 0;
      do {
        m = MASCOT[Math.floor(rnd() * MASCOT.length)];
        name = city + ' ' + m;
        guard++;
      } while (used[name] && guard < 60);
      used[name] = 1;
      var div = i < 20 ? 1 : 2;
      var base = div === 1 ? 92 - (i * 1.05) : 72 - ((i - 20) * 0.85);
      var kit = KIT[Math.floor(rnd() * KIT.length)];
      out.push({
        id: code.toLowerCase() + '_' + (i + 1),
        name: name, nameEn: name, short: city,
        division: div,
        kit: { shirt: kit.shirt, shorts: kit.shorts, trim: kit.trim },
        emblem: EMB[Math.floor(rnd() * EMB.length)],
        strength: Math.max(div === 1 ? 71 : 55, Math.min(93, Math.round(base))),
        country: code
      });
    }
    CACHE[code] = out;
    return out.map(function (t) { return t; });
  };

  /* ── 국가 적용: DS.TEAMS·DS.NAMES 를 그 나라 것으로 갈아 끼운다 ──
     game.js defaultState()(새 게임)와 load()(세이브)가 부른다. */
  C.use = function (code, opts) {
    code = String(code || 'KR').toUpperCase();
    if (!C.MAP[code]) { code = 'KR'; }
    snapKR();
    if (code === 'KR') {
      DS.TEAMS = KR_TEAMS.slice();
      DS.NAMES = { surname: KR_NAMES.surname.slice(), given: KR_NAMES.given.slice() };
    } else {
      var teams = C.league(code);
      DS.TEAMS = teams;
      DS.NAMES = { surname: C.byCode(code).surnames.slice(), given: C.byCode(code).givens.slice() };
    }
    if (DS.resetNames) { DS.resetNames(); }
    C.code = code;
    C.pending = '';
    if (!(opts && opts.silent) && DS.I18N && DS.I18N.applyCountryName) { DS.I18N.applyCountryName(code); }
    return code;
  };

  /* 새 게임에서 쓸 나라를 미리 정해 둔다(창단식 첫 단계 → defaultState) */
  C.setPending = function (code) {
    code = String(code || 'KR').toUpperCase();
    C.pending = C.MAP[code] ? code : 'KR';
    return C.pending;
  };

  /* ── 새 나라로 세이브를 다시 만든다(창단식 중에만 — 경기 전이므로 안전) ── */
  C.applyToSave = function (st, code) {
    if (!st) { return st; }
    st.country = String(code || 'KR').toUpperCase();
    return st.country;
  };

  C.ensure = function (st) {
    if (!st) { return 'KR'; }
    if (!st.country || !C.MAP[st.country]) { st.country = 'KR'; }
    return st.country;
  };

  /* ── 창단식 추천 구단명 — 나라별 4개(모두 창작) ── */
  C.suggest = function (code) {
    code = String(code || 'KR').toUpperCase();
    if (code === 'KR') { return ['꼬마일레븐 FC', '번개 유나이티드', '에메랄드 FC', '하늘바람 FC']; }
    var c = C.byCode(code), out = ['Little Eleven FC'], i;
    if (!c.cities) { return out; }
    for (i = 0; i < 3; i++) {
      out.push(c.cities[(i * 3) % c.cities.length] + ' ' + MASCOT[(i * 7 + 5) % MASCOT.length]);
    }
    return out;
  };

  /* QA·검수용 */
  C.teams = function (code) { return C.league(code) || []; };
})(window);
