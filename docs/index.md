---
title: Welcome
layout: landing
nav_order: 1
description: A Mac app for making and editing images from a written description with the open-weight MOSS-Image and Qwen-Image-Edit models. Free, open source, and local.
image: /assets/hero/ice-cream.webp
---

<section class="hero">
  <h1>Make and edit images from a description, on your Mac.</h1>
  <figure>
    <img src="assets/hero/ice-cream.webp" width="768" height="432"
         alt="Three glass bowls of ice cream on a diner counter in morning light, with handwritten cards reading CHOCOLATE, CHERRY, and PLAIN">
    <figcaption>
      <span class="prompt">three glass bowls of ice cream on a diner counter in the morning light, chocolate ice
      cream on the left, black cherry ice cream in the middle, and vanilla ice cream on the right, with folding
      handwritten cards in front of them saying “CHOCOLATE”, “CHERRY” and “PLAIN”</span>
      <span class="meta">768 × 432 · 20 steps · 42 seconds on a Mac Studio (M3 Ultra) ·
      <a href="performance.html">other Macs</a></span>
    </figcaption>
  </figure>
</section>

{% include download.html %}

<aside class="based-on">
  <p><strong>Built on open models.</strong> New images are made by
  <a href="https://github.com/OpenMOSS/MOSS-Image">MOSS-Image</a> (OpenMOSS Team and MOSI.AI), edits by
  <a href="https://huggingface.co/Qwen/Qwen-Image-Edit-2511">Qwen-Image-Edit-2511</a>, and descriptions by
  <a href="https://huggingface.co/Qwen/Qwen3.5-9B">Qwen3.5-9B</a> (both by the Qwen Team). Blokjutsu is an
  independent project that is not affiliated with MOSS or Qwen.</p>
  <p class="more"><a href="credits.html">Credits and licenses</a></p>
</aside>

## Change an image

<div class="pair">
  <figure><img src="assets/examples/from-image/cy-young-000.jpg" width="369" height="640" loading="lazy"
    alt="A 1909–1911 baseball card of Cy Young"><figcaption>Start from an image: a 1909–1911 baseball card</figcaption></figure>
  <figure><img src="assets/examples/from-image/cy-young-085.webp" width="368" height="640" loading="lazy"
    alt="The same pose redone as a modern color card with a red hat and a sunset"><figcaption>Describe the image you want: a modern color card, red hat, golden-hour sunset</figcaption></figure>
</div>

Generate an image based on a reference image. Change details of the entire image or just selected parts.

[Working from an image](from-a-picture.md) [More examples](examples.md#starting-from-an-image)
{: .more}

## Put things where you want them

<div class="pair wide">
  <figure><img src="assets/examples/layouts/cafe-boxes.webp" width="1344" height="896" loading="lazy"
    alt="The layout's boxes over the image: the awning, the chalkboard, its title and its menu lines, the waiter, his tray, the café tables, the street and two cats"><figcaption>The layout: a box for each thing, and the words for the menu</figcaption></figure>
  <figure><img src="assets/examples/layouts/cafe.webp" width="1344" height="896" loading="lazy"
    alt="A Paris sidewalk café under a red awning: a waiter in a white apron holding a tray of sushi rolls, a chalkboard headed Menu du Jour listing eight dishes with prices, a ginger cat and a black-and-white cat watching from the cobblestones, and café tables on the right"><figcaption>The image: everything where it was drawn, the menu word for word</figcaption></figure>
</div>

Draw boxes for characters, objects, or text and describe what goes in them.

[Layouts](layouts.md)
{: .more}

## Describe an image

![The Describe Image window: a 1942 photograph of two women and a child cycling in a park, with short, medium, and long descriptions beside it](assets/screenshots/describe.webp)

Generate descriptions of an image in three lengths.

[Describing images](describing.md)
{: .more}

## The application

![The Blokjutsu window: the controls on the left; on the right, the ice cream image with its settings and buttons beneath it](assets/screenshots/main-window.webp)

The main window shows the controls on the left and the generated images on the right.

[Getting started](making-images.md)
{: .more}

## Stays on your Mac

Blokjutsu generates images and descriptions using your Mac's own processor and memory. Prompts, images, and
descriptions never leave your Mac. Blokjutsu only uses the internet to download models when you ask it to.

[What runs where](local.md)
{: .more}
