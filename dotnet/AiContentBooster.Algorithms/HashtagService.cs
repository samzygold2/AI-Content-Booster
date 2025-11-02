using System.Text.RegularExpressions;

namespace AiContentBooster.Algorithms;

public static class HashtagService
{
    private static readonly HashSet<string> Stopwords = new(StringComparer.OrdinalIgnoreCase)
    {
        "a","an","the","and","or","for","to","of","in","on","with","is","are","was","were","be","as","by","at","from","it","this","that","these","those","your","our","you","we","us","they","their","i"
    };

    private static readonly Regex TokenRe = new("[A-Za-z0-9_#@]+", RegexOptions.Compiled);

    // Each entry: (hashtag, tokens)
    private static readonly Dictionary<string, List<(string tag, List<string> tokens)>> BaseHashtags = new(StringComparer.OrdinalIgnoreCase)
    {
        ["generic"] = new()
        {
            ("ai", new(){"ai","artificial","intelligence","ml","gpt","models","automation"}),
            ("machinelearning", new(){"ml","machine","learning","models","training","inference"}),
            ("productivity", new(){"workflow","time","optimize","efficiency","tools","tips"}),
            ("marketing", new(){"marketing","content","growth","brand","ads","campaign"}),
            ("contentmarketing", new(){"content","marketing","copy","social","media","strategy"}),
            ("startup", new(){"startup","founder","build","launch","saas","mvp"}),
            ("design", new(){"design","ux","ui","interfaces","wireframe","prototyping"}),
            ("coding", new(){"code","programming","dev","software","bug","feature"}),
            ("javascript", new(){"js","javascript","node","react","frontend"}),
            ("python", new(){"python","fastapi","flask","data","scripts"}),
            ("video", new(){"video","shorts","reels","tiktok","vertical","9:16","edit"}),
            ("photography", new(){"photo","camera","shoot","lightroom","edit"}),
            ("fitness", new(){"fitness","workout","gym","health","wellness"}),
            ("travel", new(){"travel","trip","adventure","explore","tour"}),
            ("food", new(){"food","recipe","cook","taste","kitchen"}),
            ("finance", new(){"finance","invest","stocks","money","wealth"}),
            ("education", new(){"learn","education","study","course","lesson"}),
        },
        ["X"] = new()
        {
            ("SocialMedia", new(){"tweet","threads","social","media","x","twitter"}),
            ("GrowthHacking", new(){"growth","rate","engagement","reach","algo"}),
        },
        ["Instagram"] = new()
        {
            ("Reels", new(){"reels","vertical","shortform","music","trend"}),
            ("InstaGrowth", new(){"instagram","ig","creator","reel","story"}),
        },
        ["LinkedIn"] = new()
        {
            ("LinkedInTips", new(){"linkedin","b2b","career","network","professional"}),
            ("PersonalBranding", new(){"brand","credibility","authority","portfolio"}),
        },
        ["TikTok"] = new()
        {
            ("TikTokTips", new(){"tiktok","fyp","short","viral","trend"}),
            ("CreatorEconomy", new(){"creator","economy","ugc","sponsor"}),
        },
        ["YouTube"] = new()
        {
            ("YouTubeShorts", new(){"shorts","youtube","vertical","views","subscribers"}),
            ("CreatorTips", new(){"creator","tips","channel","analytics"}),
        },
    };

    private static readonly Dictionary<string, List<string>> Trends = new(StringComparer.OrdinalIgnoreCase)
    {
        ["X"] = new(){"GrowthHacking","ai","productivity"},
        ["Instagram"] = new(){"Reels","design","contentmarketing"},
        ["LinkedIn"] = new(){"PersonalBranding","education","startup"},
        ["TikTok"] = new(){"TikTokTips","video","ai"},
        ["YouTube"] = new(){"YouTubeShorts","CreatorTips","coding"},
    };

    public static List<string> SuggestHashtags(string text, string platform, bool isShortForm)
    {
        platform = string.IsNullOrWhiteSpace(platform) ? "generic" : platform;
        var inventory = InventoryFor(platform);
        if (inventory.Count == 0)
            inventory = BaseHashtags["generic"].ToList();

        var tokens = Tokenize(text);
        var docs = new List<List<string>> { tokens };
        docs.AddRange(inventory.Select(i => i.tokens));
        var idf = Idf(docs);
        var textVec = Tfidf(tokens, idf);

        var ranked = new List<(string tag, double score)>();
        foreach (var (tag, tks) in inventory)
        {
            var tagVec = Tfidf(tks, idf);
            var score = Cosine(textVec, tagVec);
            if (Trends.TryGetValue(platform, out var platTrends) && platTrends.Contains(tag))
                score *= 1.1;
            if (isShortForm && (tks.Contains("short") || tks.Contains("vertical") || tks.Contains("reels") || tks.Contains("shorts")))
                score *= 1.05;
            ranked.Add((tag, score));
        }

        var top = ranked.OrderByDescending(r => r.score)
                        .Select(r => r.tag)
                        .Distinct(StringComparer.OrdinalIgnoreCase)
                        .Take(5)
                        .Select(t => "#" + t)
                        .ToList();
        return top;
    }

    private static List<(string tag, List<string> tokens)> InventoryFor(string platform)
    {
        var list = new List<(string tag, List<string> tokens)>();
        if (BaseHashtags.TryGetValue("generic", out var gen)) list.AddRange(gen);
        if (BaseHashtags.TryGetValue(platform, out var plat)) list.AddRange(plat);
        return list;
    }

    private static List<string> Tokenize(string text)
    {
        var tokens = TokenRe.Matches(text ?? string.Empty)
            .Select(m => m.Value.ToLowerInvariant())
            .Where(t => !Stopwords.Contains(t))
            .ToList();
        return tokens;
    }

    private static Dictionary<string, double> Tf(IEnumerable<string> tokens)
    {
        var counts = new Dictionary<string, double>(StringComparer.OrdinalIgnoreCase);
        double n = 0;
        foreach (var t in tokens)
        {
            n += 1;
            counts[t] = counts.TryGetValue(t, out var v) ? v + 1 : 1;
        }
        if (n == 0) n = 1;
        foreach (var k in counts.Keys.ToList()) counts[k] /= n;
        return counts;
    }

    private static Dictionary<string, double> Idf(List<List<string>> docs)
    {
        var vocab = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        foreach (var d in docs) foreach (var t in d.Distinct(StringComparer.OrdinalIgnoreCase)) vocab.Add(t);
        var idf = new Dictionary<string, double>(StringComparer.OrdinalIgnoreCase);
        var total = (double)docs.Count;
        foreach (var term in vocab)
        {
            var df = docs.Count(d => d.Contains(term));
            idf[term] = Math.Log((total + 1.0) / (df + 1.0)) + 1.0;
        }
        return idf;
    }

    private static Dictionary<string, double> Tfidf(IEnumerable<string> tokens, Dictionary<string, double> idf)
    {
        var tf = Tf(tokens);
        var vec = new Dictionary<string, double>(StringComparer.OrdinalIgnoreCase);
        foreach (var k in idf.Keys)
        {
            tf.TryGetValue(k, out var tfv);
            idf.TryGetValue(k, out var idfv);
            vec[k] = tfv * idfv;
        }
        return vec;
    }

    private static double Cosine(Dictionary<string, double> a, Dictionary<string, double> b)
    {
        double dot = 0;
        foreach (var (k, av) in a)
        {
            if (b.TryGetValue(k, out var bv)) dot += av * bv;
        }
        double na = Math.Sqrt(a.Values.Sum(v => v * v));
        double nb = Math.Sqrt(b.Values.Sum(v => v * v));
        if (na == 0) na = 1e-9;
        if (nb == 0) nb = 1e-9;
        return dot / (na * nb);
    }
}
