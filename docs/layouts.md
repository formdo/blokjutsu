---
title: Layouts
parent: Making images
nav_order: 2
---

# Layouts

A layout says where things go. You draw boxes on the image and say what each one holds: an object, a person or
character, or words. MOSS-Image follows the boxes closely: things land in their boxes, and lettering is sized
to fill its box.

![The layout editor with the Paris café layout: on the left, the whole image's description and style, the list of ten boxes with the menu's text box selected, the Add Text, Add Object and Add Character buttons, and the selected box's kind, words (the menu, one dish per line) and description; on the right, the boxes drawn on the page: the awning, the waiter and his tray, the chalkboard with its title and menu, the café tables, the street and the two cats](assets/screenshots/layout-editor.webp)

## Making a layout

1. Set the image's **Size**. (You can change it later. The boxes stretch with the image.)
2. Click **Edit Layout…** beside the prompt. Whatever you had typed becomes the description of the whole image.
3. Drag on the image to draw a box, or use **Add Text**, **Add Object** or **Add Character**. Describe it in its
   **Description**. **Kind** changes what kind of box it is. For a text box, type the exact words under
   **Words**, pressing Return for a new line. Drag the handle under any text box to make it taller.
4. Describe the whole image at the top: subject, setting, style, light.
5. Under it, **Style** takes a few words for the kind of image, separated by commas ("poster, watercolour").
   It is optional. **Negative prompt** says what to keep out of the image.
6. Close the window and **Generate**.

The controls are on the left and the image on the right. Drag the divider between them to give the image more
room, or click the divider's tab to close or open the controls. A note under the image says what is still
missing, and the boxes still to fill in are tinted yellow.

## Moving and resizing boxes

- Drag a box to move it, and drag its corners or sides to resize it. Edges and centers snap to the image and to
  each other, shown by pink lines. Edges land on multiples of 16 pixels. Hold Option (⌥) while dragging to move
  a single pixel at a time.
- The arrow keys (← → ↑ ↓) move the selected box 16 pixels at a time, or 1 pixel while you hold Shift (⇧).
- The Delete key deletes the selected box.
- Where boxes overlap, a click picks the smallest one, so you can pick the words on a sign from inside the sign.

## Tips

- **A text box's size is the lettering's size.** Draw a big box for a big title, a small one for small print.
  Lines that should stay together go in one box; lines placed separately get their own boxes.
- **Say how things look in each box's description**: for text, the lettering (chalk, painted, bold, its color).
- **Boxes can overlap.** The words on a sign go inside the sign's box.
- **Character or object?** Use **Character** for a person, animal or other character as a whole, and describe
  their face, hands or clothes in its description. Use **Object** for everything else.
- **Many boxes?** An **Adherence** of 6 holds them more firmly.

## Examples

<div class="pair wide">
  <figure><img src="assets/examples/layouts/cafe-boxes.webp" width="1344" height="896" loading="lazy"
    alt="The café layout's boxes over the image"><figcaption>The boxes, drawn over the image made from them</figcaption></figure>
  <figure><img src="assets/examples/layouts/cafe.webp" width="1344" height="896" loading="lazy"
    alt="A Paris sidewalk café under a red awning: a waiter in a white apron holding a tray of sushi rolls, a chalkboard headed Menu du Jour listing eight dishes with prices, a ginger cat and a black-and-white cat watching from the cobblestones, and café tables on the right"><figcaption>The image</figcaption></figure>
</div>

A Paris café, 1344 × 896, ten boxes, styled as a "vintage 35mm color photograph". The menu is one text box: eight
lines in informal chalk, French accents and euro prices word for word; its title, "Menu du Jour", is a second
text box in gilt letters. The waiter and the two cats are **Character** boxes, each cat described down to its
coat. The sushi on the menu and on the waiter's tray, in its own small box, was added to see whether the model
would follow a layout that made no sense for a French café. It did.

<div class="pair wide">
  <figure><img src="assets/examples/layouts/date-boxes.webp" width="1344" height="896" loading="lazy"
    alt="The date layout's boxes over the image"><figcaption>The boxes</figcaption></figure>
  <figure><img src="assets/examples/layouts/date.webp" width="1344" height="896" loading="lazy"
    alt="A couple toasting with red wine at a candlelit table by a window with the Eiffel Tower, a waiter looking on"><figcaption>The image</figcaption></figure>
</div>

Dinner in Paris, 1344 × 896, eight boxes: the window, the man, the woman, the waiter, the table, the bottle,
and a box for each glass, side by side, so the glasses meet in a toast.

<div class="pair">
  <figure><img src="assets/examples/layouts/tempest-witch-boxes.webp" width="912" height="1280" loading="lazy"
    alt="The card layout's boxes over the card: the frame, the name, the number's burst and the number, the image, the class line, the rules panel with its title, rules and hook, and the stat band"><figcaption>The boxes</figcaption></figure>
  <figure><img src="assets/examples/layouts/tempest-witch.webp" width="912" height="1280" loading="lazy"
    alt="A violet 1960s comic-style game card: TEMPEST WITCH in red comic lettering with an 8 in a yellow burst, a silver-haired sorceress in a violet cloak calling lightning on the steps of a ziggurat, WIZARD in black capitals, a yellow caption box reading Call the Thunder, Every enemy loses 2. Discard a card to make it 4, and The storm answers only to those it fears, and STR 8 · CON 11 · CHA 17 on a black band"><figcaption>The card</figcaption></figure>
</div>

A game card, 912 × 1280 (a playing card's shape), eleven boxes: the frame, the name, the number in a burst, the
image, the class, a rules panel holding the ability, its rules and a hook, and the stats. Each text box
describes its own lettering ("hand-lettered comic capitals"), and the Style is "1960s sword and sorcery comic
book, Ben-Day halftone dots, heavy black ink, four-colour printing". To try it, paste
[its layout](assets/examples/layouts/tempest-witch.json) as the prompt.

<div class="pair cards">
  <figure><img src="assets/examples/layouts/meteor-ronin.webp" width="608" height="853" loading="lazy"
    alt="A red anime-style game card: Meteor Ronin with a 7 in a star, a young swordsman with a glowing blade under falling meteors, FIGHTER, the ability Shard Strike, and STR 16 · CON 13 · CHA 9"><figcaption><a href="assets/examples/layouts/meteor-ronin.json">Meteor Ronin</a></figcaption></figure>
  <figure><img src="assets/examples/layouts/thornwarden.webp" width="608" height="853" loading="lazy"
    alt="A bronze-framed painted game card: Thornwarden with a 6 in a ring, a hooded archer drawing a bow in a burning forest, RANGER, the ability Root and Bramble, the flavour line misspelled The forest rememmers every axe, and STR 13 · CON 15 · CHA 10"><figcaption><a href="assets/examples/layouts/thornwarden.json">Thornwarden</a></figcaption></figure>
  <figure><img src="assets/examples/layouts/lantern-abbess.webp" width="608" height="853" loading="lazy"
    alt="An illuminated-manuscript game card: Lantern Abbess in blackletter with a 5 in a blue quatrefoil, a stern haloed abbess in blue holding up a lantern in a gothic cloister, CLERIC, the ability Light in the Cloister, the flavour line misspelled No shadow keeps its vaws, and STR 9 · CON 14 · CHA 16"><figcaption><a href="assets/examples/layouts/lantern-abbess.json">Lantern Abbess</a></figcaption></figure>
  <figure><img src="assets/examples/layouts/silk-duellist.webp" width="608" height="853" loading="lazy"
    alt="An Art Nouveau game card in teal and gold: Silk Duellist with a 7 in a peacock-feather roundel, a masked red-haired swordswoman in a teal gown before a starry gold halo at a masquerade, ROGUE, the ability Behind the Mask, and STR 11 · CON 10 · CHA 18"><figcaption><a href="assets/examples/layouts/silk-duellist.json">Silk Duellist</a></figcaption></figure>
</div>

**The same eleven boxes**, with only the words and descriptions changed, made cards in four more looks: anime, a
fantasy paperback painting, an illuminated manuscript and an Art Nouveau poster. Click a name to get that card's
layout.

**Check the text.** Lettering is usually right but not always. The Thornwarden's layout says "The forest
remembers every axe", but the card reads "rememmers". The Lantern Abbess's says "vows", but every try came out
"vaws". Generate again, or fix it with [Edit](editing.md): "change vaws to vows".

<div class="pair wide">
  <figure><img src="assets/examples/layouts/character-sheet-layout.webp" width="1600" height="1176" loading="lazy"
    alt="The layout editor with a character sheet's layout: boxes for a title, three full-length views of a dwarf from the front, side and back, a close-up of his eyes, his battle axe, shield and helmet, an action shot, and a studio name"><figcaption>The layout</figcaption></figure>
  <figure><img src="assets/examples/layouts/character-sheet.webp" width="1200" height="800" loading="lazy"
    alt="A film character sheet titled Foobart Grog, Dwarf Fighter, Level 1: a blond-bearded dwarf in chain mail and a blue tunic seen from the front, side and back, a close-up of his blue eyes, his axe, blue heater shield and dented helmet, an action shot of him swinging the axe behind the shield, and ROLL PLAY Studios"><figcaption>The image</figcaption></figure>
</div>

A character sheet: ten boxes, each the same dwarf in a different view, plus his gear and two lines of text.
Because they are all one image, MOSS-Image draws the same character in every box: the same face, beard,
chain mail and dents in the helmet. That makes a layout the most reliable way to get several views of one
character, for instance to use one of them as a reference image in an [edit](editing.md).

## Blokjutsu understands Chinese

Prompts and layouts can be written in Chinese, and Chinese text is lettered as written. This is the same game card
layout, with every description, the style and all the card's text in Chinese, in the style of *gongbi* (工笔重彩),
fine-line Chinese painting in heavy colour. To try it, paste [its layout](assets/examples/layouts/qingyun.json) as
the prompt.

<div class="pair editor">
  <figure><img src="assets/examples/layouts/qingyun-layout.webp" width="1600" height="1520" loading="lazy"
    alt="The layout editor with the card's layout written in Chinese: the description, the style, and boxes for the frame, 青云道长, the 9 and its roundel, the Daoist, 道士, the rules panel with 五雷正法, its rules and a flavour line, and 力 8 · 体 12 · 魅 16"><figcaption>The layout</figcaption></figure>
  <figure><img src="assets/examples/layouts/qingyun.webp" width="912" height="1280" loading="lazy"
    alt="A red and gold Chinese game card: 青云道长 in black brush script with a gold 9 in a roundel, a white-bearded Daoist priest in an azure robe raising a sword, burning yellow talismans before him, lightning over a temple on a misty peak, 道士, the ability 五雷正法 with its rules, the red line 符到之处，邪祟无踪。, and 力 8 · 体 12 · 魅 16 on a black band"><figcaption>The card</figcaption></figure>
</div>

Master Qingyun, a Daoist priest. His ability, 五雷正法, is the Rite of the Five Thunders: "Every enemy loses 3 life.
Discard a card to stun one enemy." The red line reads "Where the talisman goes, evil spirits vanish."

**Every character on the card is right.** Two things are not. The writing on the burning talismans is gibberish
that only looks like charm script. And the layout asks for a peach-wood sword (桃木剑), the traditional Daoist
exorcist's sword, but he holds a steel one. Three more tries, up to Adherence 8, also got every character on the
card right, but all had gibberish talismans and a steel sword.

## Using, setting aside, and deleting a layout

- While a layout is in use, the prompt box shows **Layout in use:**, its description and how many boxes it
  has. Click it to edit.
- **Remove Layout** goes back to the typed prompt. The layout is kept, even after you quit, and a grey line under
  the prompt says so; **Edit Layout…** (or the line) brings it back. **Delete All History…** deletes it.
- **Delete Layout** throws it away. It only asks first if the layout would be lost for good: if an image was made
  from it as it is, it's deleted at once.
- Every image made from a layout keeps it. **Edit Layout…** on the image's card puts its settings back and
  opens the layout with the image behind the boxes, so you can see what to nudge. **Reuse Settings** brings
  the layout back too.

## Pasting a layout

A layout written as JSON, such as the examples in the [MOSS-Image User
Guide](https://github.com/OpenMOSS/MOSS-Image/blob/main/USERGUIDE.md#layout-prompts-experimental){:target="_blank"},
can be pasted as the prompt: it becomes the layout in use at once, and Size changes to the size it was drawn
for. **Edit Layout…** opens it in the editor. The format is described in
[Technical notes](technical-notes.md#json-layouts).
