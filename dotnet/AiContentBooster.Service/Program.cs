using AiContentBooster.Algorithms;
using Microsoft.AspNetCore.Mvc;

var builder = WebApplication.CreateBuilder(args);

// Bind to localhost:5055
builder.WebHost.UseUrls("http://127.0.0.1:5055");

var app = builder.Build();

app.MapPost("/api/hashtags/suggest", ([FromBody] HashtagRequest req) =>
{
    var tags = HashtagService.SuggestHashtags(req.Text, req.Platform, req.IsShortForm);
    return Results.Json(new HashtagResponse(tags));
});

app.MapPost("/api/boost/decide", ([FromBody] BoostRequest req) =>
{
    var (recommend, budget, score) = BoostingService.DecideBoost(
        req.Text, req.Platform, req.IsShortForm, req.Views, req.Likes, req.Comments, req.AvgWatchSec);
    return Results.Json(new BoostResponse(recommend, budget, score));
});

app.Run();

record HashtagRequest(string Text, string Platform, bool IsShortForm);
record HashtagResponse(List<string> Hashtags);

record BoostRequest(
    string Text,
    string Platform,
    bool IsShortForm,
    int? Views,
    int? Likes,
    int? Comments,
    double? AvgWatchSec
);
record BoostResponse(bool Recommend, double Budget, double Score);
