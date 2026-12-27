# Hitster Bingo Companion – v1.4

Magyar nyelvű, mobilra optimalizált, offline-képes PWA társalkalmazás a Hitster Bingo játékhoz. Bopster-kártyákkal is használható.

## Fő funkciók
- A és B nehézségi mód, öt kategória mindkét módban.
- 2–10 játékos, játékosonként külön véletlen 5×5-ös bingótábla.
- Véletlen kategóriasorsolás, 25 másodperces vagy állítható időzítő, illetve időkorlát nélküli mód.
- Válaszok játékosonkénti rögzítése és automatikus ellenőrzése.
- A kör eredménye a véglegesítés után is visszanyitható: javíthatók a válaszok és pótolhatók a kihagyott Bingo-jelölések.
- A kör lezárása után a következő kör a Bingo „Következő kör” gombjával vagy az Android Bopster „Következő” vezérlőjével is szabályosan indítható; az utóbbi automatikusan sorsol kategóriát és tiszta válaszlapot készít.
- Az Android zeneindítási és következő szám vezérlői előzetesen ellenőrzik a Bingo állapotát: nem engedik elindítani vagy átugrani a számot, ha előbb még a kör válaszait vagy a kihagyott mezőket kell rendezni.
- A játékállás automatikus mentése az eszköz böngészőjében.
- Mentés exportálása és importálása JSON-fájllal, így készülékek között is átvihető.
- Több eszközös szobajáték Firebase Anonymous Auth + Cloud Firestore használatával; 4 számjegyű szobakód, host által vezérelt körök, valós idejű állapotszinkronizálás.
- Minden résztvevő a saját telefonján látja a saját, külön generált bingótábláját, és csak a saját válaszmezőjét szerkeszti.
- Szobamenet automatikus visszacsatlakozása ugyanazon az eszközön.
- Service worker és web app manifest: HTTPS-tárhelyről telepíthető, offline gyorsítótárazással.
- Bopster-kártyák színe nem befolyásolja a véletlenül sorsolt kategóriát.

## Egyesített játékmódok – Bingo és Idővonal

Az egyesített alkalmazásban a játékosok ugyanabból a felületből választhatják ki a klasszikus **Idővonal** vagy a **Bingo** játékmódot.

- **Idővonal:** a Hitster Tracker meglévő szabályai, játékosai, csapatai, zsetonjai, lopási lehetőségei, mentései és többeszközös szobái maradnak érvényben.
- **Bingo:** a jelenlegi Bingo-játékmenet, saját bingótáblák, kategóriák, időmérő és privát válaszok változatlanul megmaradnak.
- **Közös zene:** az Android alkalmazás egyetlen, folyamatosan betöltve tartott Bopster Live WebView-t használ. A két játékmód ugyanazt a zenei motort vezérli; a felismert dal adatai az éppen aktív módhoz kerülnek. Az időmérő csak Bingo módban indul el.
- **Külön mentési és szobasémák:** a Tracker továbbra is a Firebase `rooms` kollekcióját, a Bingo pedig a `bingoRooms` kollekciót használja. A két adatsémát nem vonjuk össze.
- **Visszaváltás:** az Android felső játékmód-választójával, illetve a webes Tracker nézet bal felső „Játékmódok” gombjával lehet visszatérni a választóhoz.

A Tracker eredeti repója külön, változatlan referenciaként megmarad: [hitster-tracker](https://github.com/fgeri7/hitster-tracker). Az integrált változat a Bingo repó `tracker/` könyvtárából kerül publikálásra.

## Több eszközös mód beállítása
1. Az alkalmazás a korábbi Hitster Trackerrel közös Firebase-projektet használja (`hitster-tracker`), külön `bingoRooms` Firestore kollekcióval.
2. A Firebase Console → Authentication → Sign-in method részen legyen engedélyezve az **Anonymous** bejelentkezés.
3. A meglévő Firestore Security Rules fájlban, a `match /databases/{database}/documents` blokkon belül add hozzá a `firestore-bingo-rules.snippet` fájlban lévő `match /bingoRooms/{roomId}` blokkot. **Ne cseréld le a teljes szabálykészletet**, mert a Tracker meglévő `rooms` szabályait és más kollekcióit meg kell őrizni.
4. Publikáld a Firestore szabályokat. A kliensoldali Firebase-konfiguráció a Tracker projekt webes app-azonosítója; titkos admin kulcsot az alkalmazás nem tartalmaz.

## GitHub Pages publikálás

Az alkalmazás automatikusan publikálódik a [GitHub Pages webhelyre](https://fgeri7.github.io/hitster-bingo-companion/).

- A forráscsomag a `_source/` mappában tárolt, darabolt gzip/tar archívum.
- A `.github/workflows/deploy.yml` minden `main` branch push után visszaállítja a fájlokat, lefuttatja a játékmenet- és adatvédelmi regressziós teszteket, ellenőrzi a JavaScriptet és a manifestet, majd publikálja a webalkalmazást.
- A GitHub Pages forrása **GitHub Actions**.
- A sikeres telepítést a repository **Actions** fülén a „Deploy Hitster Bingo to GitHub Pages” futás jelzi.

## Használat – PWA változat
1. Nyisd meg a publikált HTTPS-webcímet.
2. Androidon Chrome-ban nyisd meg a webcímet, majd válaszd a menüben az „Alkalmazás telepítése” vagy „Hozzáadás a kezdőképernyőhöz” lehetőséget.
3. Több eszközös játékhoz a házigazda adja meg a nevét, hozza létre a szobát, majd ossza meg a négyjegyű kódot. A többiek a saját telefonjukon adják meg a nevüket és a kódot. A házigazda legalább két játékos csatlakozása után indíthatja a partit.
4. A zenelejátszást a Bopster-kártya QR-kódjával indítsátok el.
5. A DJ a kártyáról beírja az előadót, a címet és az évet. Az alkalmazás ellenőrzi a válaszokat.
6. Ha a társaság eltérően ítél meg egy választ, a házigazda a kör eredményénél javíthatja a döntést. A véglegesítés után az **Eredmény javítása / visszanyitása** gombbal ismét szerkeszthető a kör, például a kihagyott Bingo-mezők bejelöléséhez.
7. A következő kör csak a véglegesített eredmény után indul. Androidon a Bopster **Következő** vezérlője is továbblépteti a Bingo-kört, kisorsolja a következő kategóriát és elindítja az időmérőt.

## Mentés és adatvédelem
- Az egyeszközös mód mentése helyi böngészőtárhelyre történik.
- A többeszközös szobák közös állapota a Firebase Firestore-ban tárolódik. A szobadokumentum nem tartalmazza a játékosok válaszszövegét vagy Firebase-azonosítóit; a beadott válaszok privát műveleti dokumentumokon jutnak el a házigazdához, aki helyben dolgozza fel őket.
- A résztvevő a saját válaszát és a saját eredményéhez szükséges adatokat látja; a házigazda kezeli a teljes válaszlistát.
- A szobamenet ugyanazon az eszközön automatikusan visszaállítható, ha a böngésző megőrizte a Firebase anonim munkamenetet.
- A böngésző tárhelyének törlése a helyi mentést is törölheti. Fontos parti előtt exportáljatok biztonsági másolatot.

## Android alkalmazás – Bopster Live integráció
- Az Android APK-ban a Bingo a főképernyő; a **Zene** gombbal lehet átváltani a Bopster Live-ra.
- A Bopsterben playlistet kell választani; a fizikai kártyák QR-kódját nem kell beolvasni.
- A **Lejátszás**, **Felfedés** és **Következő** vezérlők a Bingo képernyőről használhatók.
- A **Kör lezárása + felfedés** vezérlő a Bingo időmérőjét is lezárja, mielőtt felfedi a Bopster-kártyát.
- A felfedett Bopster-kártya látható szövegéből az alkalmazás megpróbálja átvenni az előadót, a címet és az évet. Ez kísérleti felületi integráció, nem hivatalos Bopster API, ezért valódi készüléken ellenőrizni kell.

## Korlátok
- A PWA önmagában nem tartalmaz zenelejátszást vagy automatikus Bopster-adatátvételt; ezek az Android-változat kísérleti integrációjához tartoznak.
- A többeszközös módhoz internetkapcsolat és a Firestore szabályblokk egyszeri hozzáadása szükséges.
- A házigazda eszközének online kell maradnia a parti alatt.
- Nem tartalmaz zenelejátszást, Bopster/HITSTER QR-olvasást vagy automatikus kártyafelismerést.
- Nem hivatalos Hitster-termék.
- Az automatikus cím- és előadó-ellenőrzés ékezet- és kis/nagybetű-független pontos egyezés; a vitás válaszok kézzel javíthatók.

## Fejlesztői ellenőrzés
- `node --check app.js`
- `node test-foolproof.js site`
- `node test-rules.js site`
- Android build: `node test-native-flow.js`

## Fizikai bingó mód
- Az Android APK a fizikai bingó játékmenetét is beágyazva tartalmazza; a módváltás után új APK telepítése szükséges a frissítésekhez.
- Fizikai módban a játékosok a saját nyomtatott lapjukon jelölnek; az alkalmazás csak a kategóriát, az időzítőt és a Bopster-kártya adatait kezeli.
