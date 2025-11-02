namespace AiContentBooster.Algorithms;

public static class BoostingService
{
    private static readonly Dictionary<string, double> PlatformWeights = new(StringComparer.OrdinalIgnoreCase)
    {
        ["X"] = 1.0,
        ["Instagram"] = 1.1,
        ["LinkedIn"] = 0.95,
        ["TikTok"] = 1.15,
        ["YouTube"] = 1.1,
    };

    private static double ScoreFromText(string text, bool isShortForm)
    {
        var t = (text ?? string.Empty).ToLowerInvariant();
        var length = t.Length;
        double score = length < 120 ? 0.3 : (length < 240 ? 0.45 : 0.5);
        if (t.Contains("follow") || t.Contains("subscribe") || t.Contains("learn more") || t.Contains("check out") || t.Contains("watch"))
            score += 0.05;
        if (t.Contains('#')) score += 0.03;
        if (isShortForm) score += 0.05;
        return Math.Min(score, 0.8);
    }

    public static (bool recommend, double budget, double score) DecideBoost(
        string text,
        string platform,
        bool isShortForm,
        int? views = null,
        int? likes = null,
        int? comments = null,
        double? avgWatchSec = null)
    {
        double baseScore = ScoreFromText(text, isShortForm);
        if (views.HasValue && views.Value > 0)
        {
            var likeRate = (likes ?? 0) / (double)Math.Max(views.Value, 1);
            var commentRate = (comments ?? 0) / (double)Math.Max(views.Value, 1);
            var engagement = 0.6 * likeRate + 0.4 * commentRate;
            baseScore += Math.Min(0.2, 1.5 * engagement);
        }
        if (isShortForm && avgWatchSec.HasValue)
        {
            baseScore += Math.Min(0.1, Math.Max(0.0, (avgWatchSec.Value - 20.0) / 200.0));
        }
        PlatformWeights.TryGetValue(platform ?? "", out var platW);
        if (platW <= 0) platW = 1.0;
        var score = Math.Max(0.0, Math.Min(1.0, baseScore * platW));
        var recommend = score >= 0.55;
        var budget = Math.Round(5.0 + 45.0 * score, 2);
        return (recommend, budget, Math.Round(score, 3));
    }
}
