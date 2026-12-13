# Hitster Bingo Companion – v1.2

Magyar nyelvű, mobilra optimalizált, offline-képes PWA társalkalmazás a Hitster Bingo játékhoz. Bopster-kártyákkal is használható.

## Fő funkciók
- A és B nehézségi mód, öt kategória mindkét módban.
- 2–10 játékos, játékosonként külön véletlen 5×5-ös bingótábla.
- Véletlen kategóriasorsolás, 25 másodperces vagy állítható időzítő, illetve időkorlát nélküli mód.
- Válaszok játékosonkénti rögzítése és automatikus ellenőrzése.
- A kör eredményének kézi felülbírálása a véglegesítés előtt.
- A játékállás automatikus mentése az eszköz böngészőjében.
- Mentés exportálása és importálása JSON-fájllal, így készülékek között is átvihető.
- Több eszközös szobajáték Firebase Anonymous Auth + Cloud Firestore használatával; 4 számjegyű szobakód, host által vezérelt körök, valós idejű állapotszinkronizálás.
- Minden résztvevő a saját telefonján látja a saját, külön generált bingótábláját, és csak a saját válaszmezőjét szerkeszti.
- Szobamenet automatikus visszacsatlakozása ugyanazon az eszközön.
- Service worker és web app manifest: HTTPS-tárhelyről telepíthető, offline gyorsítótárazással.
- Bopster-kártyák színe nem befolyásolja a véletlenül sorsolt kategóriát.

## Több eszközös mód beállítása
1. Az alkalmazás a korábbi Hitster Trackerrel közös Firebase-projektet használja (`hitster-tracker`), külön `bingoRooms` Firestore kollekcióval.
2. A Firebase Console → Authentication → Sign-in method részen legyen engedélyezve az **Anonymous** bejelentkezés.
3. A meglévő Firestore Security Rules fájlban, a `match /databases/{database}/documents` blokkon belül add hozzá a `firestore-bingo-rules.snippet` fájlban lévő `match /bingoRooms/{roomId}` blokkot. **Ne cseréld le a teljes szabálykészletet**, mert a Tracker meglévő `rooms` szabályait és más kollekcióit meg kell őrizni.
4. Publikáld a Firestore szabályokat. A kliensoldali Firebase-konfiguráció a Tracker projekt webes app-azonosítója; titkos admin kulcsot az alkalmazás nem tartalmaz.

## GitHub Pages publikálás
1. A repository gyökerébe kerül a projekt teljes tartalma.
2. Az Actions fülön indítsd el egyszer a **Deploy Hitster Bingo to GitHub Pages** workflow-t a **Run workflow** gombbal. A workflow megpróbálja automatikusan engedélyezni a GitHub Pages szolgáltatást.
3. Ha a GitHub nem engedi az automatikus engedélyezést, a Settings → Pages részen válaszd a **GitHub Actions** lehetőséget forrásként, majd futtasd újra a workflow-t.
4. A workflow a későbbi `main` branch pushok után automatikusan újrapublikálja az alkalmazást.
5. A publikált cím jellemzően `https://FELHASZNALO.github.io/REPOSITORY/` alakú.

## Használat
1. Nyisd meg a publikált HTTPS-webcímet.
2. Androidon Chrome-ban nyisd meg a webcímet, majd válaszd a menüben az „Alkalmazás telepítése” vagy „Hozzáadás a kezdőképernyőhöz” lehetőséget.
3. Több eszközös játékhoz a házigazda adja meg a nevét, hozza létre a szobát, majd ossza meg a négyjegyű kódot. A többiek a saját telefonjukon adják meg a nevüket és a kódot. A házigazda legalább két játékos csatlakozása után indíthatja a partit.
4. A zenelejátszást a Bopster-kártya QR-kódjával indítsátok el.
5. A DJ a kártyáról beírja az előadót, a címet és az évet. Az alkalmazás ellenőrzi a válaszokat.
6. Ha a társaság eltérően ítél meg egy választ, a kör eredményénél a házigazda javíthatja a döntést, majd véglegesítheti az eredményt.

## Mentés és adatvédelem
- Az egyeszközös mód mentése helyi böngészőtárhelyre történik.
- A többeszközös szobák közös állapota a Firebase Firestore-ban tárolódik; a válaszokat a házigazda eszköze dolgozza fel, a beadott válaszok nem kerülnek bele a mindenki által olvasható szobaállapotba.
- A szobamenet ugyanazon az eszközön automatikusan visszaállítható, ha a böngésző megőrizte a Firebase anonim munkamenetet.
- A böngésző tárhelyének törlése a helyi mentést is törölheti. Fontos parti előtt exportáljatok biztonsági másolatot.

## Korlátok
- A többeszközös módhoz internetkapcsolat és a Firestore szabályblokk egyszeri hozzáadása szükséges.
- A házigazda eszközének online kell maradnia a parti alatt.
- Nem tartalmaz zenelejátszást, Bopster/HITSTER QR-olvasást vagy automatikus kártyafelismerést.
- Nem hivatalos Hitster-termék.
- Az automatikus cím- és előadó-ellenőrzés ékezet- és kis/nagybetű-független pontos egyezés; a vitás válaszok kézzel javíthatók.

## Fejlesztői ellenőrzés
- `node --check app.js`
- `node test-rules.js`

