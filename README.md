# Social-media-analysis---2022
A Python script that connects to the Twitter/X API (via Twython), pulls tweets on a few sample topics, and builds a directed mention network from tweets about #elections. It also visualizes the network graph and exports user mention counts to CSV.

What it does
~Authenticates with the Twitter API using credentials from environment variables
~Prints the authors of the 20 most popular tweets about "python"
~Looks up the location and follower count for @DACDTUoL, and lists its followers
~Prints 5 recent tweets about #Liverpool
~Collects 30 tweets about #elections and builds a directed graph of who mentions whom
~Adds a central "ego" node so the graph stays fully connected
~Displays the network graph inline and saves it as net_mentions.png
~Prints node/edge counts and each user's degree (mention count)
~Saves mention counts per user to mention_frequencies.csv

