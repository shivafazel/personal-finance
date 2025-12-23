SELECT title
FROM movies
JOIN ratings ON movies.id = ratings.movie_id
WHERE year >= 2018 AND rating >= 8.0
ORDER BY rating DESC;
