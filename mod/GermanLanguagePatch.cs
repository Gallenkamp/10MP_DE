// Inoffizieller Patch: Deutsch als 4. Sprache in "10 Million Pixels".
// Erweitert die fest auf 3 Sprachen ausgelegten Listen des Spiels zur Laufzeit.
using System;
using System.Reflection;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.Events;
using UnityEngine.EventSystems;
using UnityEngine.SceneManagement;
using UnityEngine.Localization;
using UnityEngine.Localization.Settings;
using UnityEngine.Localization.Components;
using TMPro;

public static class GermanLanguagePatch
{
    internal const BindingFlags F = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
    internal const BindingFlags SF = BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic;
    static Sprite germanFlag;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
    public static void Init()
    {
        SceneManager.sceneLoaded += OnSceneLoaded;
        Debug.Log("[GermanPatch] geladen");
    }

    static void OnSceneLoaded(Scene scene, LoadSceneMode mode)
    {
        try { PatchSettings(); } catch (Exception e) { Debug.LogException(e); }
        try { PatchStatsDialogues(); } catch (Exception e) { Debug.LogException(e); }
    }

    static T[] Append<T>(T[] arr, T item)
    {
        var r = new T[arr.Length + 1];
        Array.Copy(arr, r, arr.Length);
        r[arr.Length] = item;
        return r;
    }

    static Sprite MakeGermanFlag(Sprite template)
    {
        if (germanFlag != null) return germanFlag;
        int w = template ? (int)template.rect.width : 64, h = template ? (int)template.rect.height : 64;
        var tex = new Texture2D(w, h, TextureFormat.RGBA32, false);
        tex.name = "DE"; tex.wrapMode = TextureWrapMode.Clamp;
        tex.filterMode = template ? template.texture.filterMode : FilterMode.Point;
        var black = new Color32(0x14, 0x14, 0x14, 0xFF);
        var red = new Color32(0xDD, 0x00, 0x00, 0xFF);
        var gold = new Color32(0xFF, 0xCE, 0x00, 0xFF);
        var px = new Color32[w * h];
        int third = h / 3;
        for (int y = 0; y < h; y++)
        {
            // y = 0 ist die unterste Zeile
            var c = y < third ? gold : (y < h - third ? red : black);
            for (int x = 0; x < w; x++) px[y * w + x] = c;
        }
        tex.SetPixels32(px);
        tex.Apply(false, true);
        float ppu = template ? template.pixelsPerUnit : 100f;
        germanFlag = Sprite.Create(tex, new Rect(0, 0, w, h), new Vector2(0.5f, 0.5f), ppu, 0, SpriteMeshType.FullRect);
        germanFlag.name = "DE_0";
        return germanFlag;
    }

    static void PatchSettings()
    {
        var t = typeof(SettingsManager);
        foreach (var sm in UnityEngine.Object.FindObjectsByType<SettingsManager>(FindObjectsInactive.Include, FindObjectsSortMode.None))
        {
            var flagsF = t.GetField("countryFlags", F);
            var flags = (Sprite[])flagsF.GetValue(sm);
            if (flags == null || flags.Length != 3) continue; // schon gepatcht oder unbekannte Version
            var de = MakeGermanFlag(flags[0]);
            flagsF.SetValue(sm, Append(flags, de));

            var dd = (TMP_Dropdown)t.GetField("languageDropdown", F).GetValue(sm);
            if (dd != null && dd.options.Count == 3) dd.options.Add(new TMP_Dropdown.OptionData("Deutsch"));

            var cornersF = t.GetField("cornerFlags", F);
            var corners = (Transform[])cornersF.GetValue(sm);
            if (corners == null || corners.Length != 3) continue;
            var last = corners[2]; var prev = corners[1];
            var clone = UnityEngine.Object.Instantiate(last.gameObject, last.parent, false);
            clone.name = "German Button";
            var rl = last as RectTransform; var rp = prev as RectTransform; var rc = clone.transform as RectTransform;
            if (rl != null && rp != null && rc != null)
                rc.anchoredPosition = rl.anchoredPosition + (rl.anchoredPosition - rp.anchoredPosition);
            else
                clone.transform.localPosition = last.localPosition + (last.localPosition - prev.localPosition);
            clone.transform.SetSiblingIndex(last.GetSiblingIndex() + 1);

            bool replaced = false;
            foreach (var img in clone.GetComponentsInChildren<Image>(true))
                if (img.sprite != null && (img.sprite == flags[2] || img.sprite.texture == flags[2].texture)) { img.sprite = de; replaced = true; }
            if (!replaced) { var img = clone.GetComponent<Image>(); if (img != null) img.sprite = de; }

            int index = 3;
            var setFromCorner = t.GetMethod("SetLanguageFromCorner", F);
            UnityAction act = () => setFromCorner.Invoke(sm, new object[] { index });
            var btn = clone.GetComponent<Button>();
            if (btn != null)
            {
                DisableCornerCalls(btn.onClick);
                btn.onClick.AddListener(act);
            }
            var et = clone.GetComponent<EventTrigger>();
            if (et != null)
                foreach (var entry in et.triggers)
                    if (DisableCornerCalls(entry.callback))
                        entry.callback.AddListener(_ => act());
            cornersF.SetValue(sm, Append(corners, clone.transform));
            Debug.Log("[GermanPatch] Sprachmenue um Deutsch erweitert");
        }
    }

    static bool DisableCornerCalls(UnityEventBase ev)
    {
        bool found = false;
        for (int i = 0; i < ev.GetPersistentEventCount(); i++)
            if (ev.GetPersistentMethodName(i) == "SetLanguageFromCorner")
            {
                ev.SetPersistentListenerState(i, UnityEventCallState.Off);
                found = true;
            }
        return found;
    }

    static void PatchStatsDialogues()
    {
        var t = typeof(StatsDialogueLocalization);
        int n = 0;
        foreach (var sdl in UnityEngine.Object.FindObjectsByType<StatsDialogueLocalization>(FindObjectsInactive.Include, FindObjectsSortMode.None))
        {
            if (!sdl.enabled || sdl.GetComponent<GermanIconOffsets>() != null) continue;
            var g = sdl.gameObject.AddComponent<GermanIconOffsets>();
            g.icons = (Transform[])t.GetField("icons", F).GetValue(sdl);
            g.offsets = new[] {
                (float[])t.GetField("offsetsEnglish", F).GetValue(sdl),
                (float[])t.GetField("offsetsJapanese", F).GetValue(sdl),
                (float[])t.GetField("offsetsChinese", F).GetValue(sdl) };
            sdl.enabled = false; // verhindert Start() und damit die IndexOutOfRangeException
            n++;
        }
        if (n > 0) Debug.Log("[GermanPatch] " + n + " Ball-Dialoge ersetzt");
    }
}

// Ersatz fuer StatsDialogueLocalization, der mit beliebig vielen Sprachen umgehen kann.
public class GermanIconOffsets : MonoBehaviour
{
    public Transform[] icons;
    public float[][] offsets;
    bool subscribed;

    void Start()
    {
        LocalizationSettings.SelectedLocaleChanged += Apply;
        subscribed = true;
        Apply(LocalizationSettings.SelectedLocale);
    }

    void OnDestroy()
    {
        if (subscribed) LocalizationSettings.SelectedLocaleChanged -= Apply;
    }

    static bool InMainMenu()
    {
        var f = typeof(MainMenuManager).GetField("inMainMenu", GermanLanguagePatch.SF);
        return f != null && (bool)f.GetValue(null);
    }

    void Apply(Locale locale)
    {
        if (this == null || icons == null || InMainMenu()) return;
        int idx = LocalizationSettings.AvailableLocales.Locales.IndexOf(locale);
        for (int i = 0; i < icons.Length; i++)
        {
            if (icons[i] == null) continue;
            float x;
            if (idx >= 0 && idx < offsets.Length && i < offsets[idx].Length) x = offsets[idx][i];
            else x = ComputeOffset(i, locale);
            icons[i].localPosition = new Vector3(x, 3.5f, 0f);
        }
    }

    // Startet beim englischen Wert und verschiebt um die Breitendifferenz des Beschriftungstextes.
    float ComputeOffset(int i, Locale locale)
    {
        float xEn = offsets[0][i];
        try
        {
            var label = icons[i].parent != null ? icons[i].parent.GetComponent<TMP_Text>() : null;
            var lse = label != null ? label.GetComponent<LocalizeStringEvent>() : null;
            var en = LocalizationSettings.AvailableLocales.GetLocale("en");
            if (label == null || lse == null || en == null) return xEn;
            var db = LocalizationSettings.StringDatabase;
            var r = lse.StringReference;
            string sEn = db.GetLocalizedString(r.TableReference, r.TableEntryReference, en);
            string sLoc = db.GetLocalizedString(r.TableReference, r.TableEntryReference, locale);
            if (string.IsNullOrEmpty(sEn) || string.IsNullOrEmpty(sLoc)) return xEn;
            float delta = label.GetPreferredValues(sLoc).x - label.GetPreferredValues(sEn).x;
            var a = label.horizontalAlignment;
            if (a == HorizontalAlignmentOptions.Right) return xEn - delta;
            if (a == HorizontalAlignmentOptions.Center) return xEn - delta / 2f;
            return xEn;
        }
        catch (Exception e)
        {
            Debug.LogException(e);
            return xEn;
        }
    }
}
