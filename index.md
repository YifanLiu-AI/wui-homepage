---
layout: redirect-home
---

<h2 class="section-label" id="about">About</h2>

<div class="about-row">
  <div class="profile-sidebar">
    {% if site.avatar %}<div class="profile-avatar"><img src="{{ site.avatar | escape }}" alt="Portrait of {{ site.title | escape }}" /></div>{% endif %}
    <div class="profile-contact" aria-label="Contact links">
      {% if site.github_link %}<a href="{{ site.github_link | escape }}" target="_blank" rel="noopener">GitHub</a>{% endif %}
      {% if site.email %}<a href="mailto:{{ site.email | escape }}">Email</a>{% endif %}
    </div>
  </div>
  <div class="about-intro">
    <p>I am <strong>{{ site.title | escape }}</strong>, {{ site.position | default: "Research Student" | escape }} at {% if site.affiliation_link %}<a href="{{ site.affiliation_link | escape }}">{{ site.affiliation | escape }}</a>{% else %}{{ site.affiliation | escape }}{% endif %}, working on <span class="keyword">embodied intelligence</span> and <span class="keyword">robotic learning</span>.</p>
    <p>I welcome research collaborations and opportunities in robotics.</p>
  </div>
</div>

## News

<div class="news-box">
  <ul class="news-list">
    {% for item in site.data.news %}
    {% assign logo = item.logo | default: "" | strip %}
    <li>
      <span class="news-date"><em>{{ item.date | escape }}</em></span>
      {% if logo != "" %}
      <span class="news-brand"><img src="{{ logo | relative_url | escape }}" alt="{{ item.logo_name | escape }}" width="72" height="28" loading="lazy" decoding="async"></span>
      {% elsif item.logo_name %}
      <span class="news-brand">{{ item.logo_name | escape }}</span>
      {% endif %}
      <span class="news-text"{% if item.title %} title="{{ item.title | escape }}"{% endif %}>{{ item.text }}</span>
    </li>
    {% endfor %}
  </ul>
</div>

## Experience

{% include experience.html %}

## Research Interests

<ul>
  {% for item in site.data.interests %}
  <li><strong>{{ item.topic }}:</strong> {{ item.detail }}</li>
  {% endfor %}
</ul>

<!-- Add selected publications and projects here when they are ready. -->
