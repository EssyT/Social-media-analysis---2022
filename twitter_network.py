import os
import networkx as nx
import pandas as pd
from twython import Twython
import matplotlib.pyplot as plt

# Credentials are loaded from environment variables instead of being hardcoded.
# Set these in your terminal before running the script, e.g.:
#   export TWITTER_APP_KEY="your_app_key_here"
#   export TWITTER_APP_SECRET="your_app_secret_here"
APP_KEY = os.environ.get("TWITTER_APP_KEY")
APP_SECRET = os.environ.get("TWITTER_APP_SECRET")

if not APP_KEY or not APP_SECRET:
    raise EnvironmentError(
        "Missing Twitter credentials. Please set TWITTER_APP_KEY and TWITTER_APP_SECRET "
        "as environment variables before running this script."
    )

twtr = Twython(APP_KEY, APP_SECRET, oauth_version=2)
ACCESS_TOKEN = twtr.obtain_access_token()
print("ACCESS TOKEN: ", ACCESS_TOKEN)
twtr = Twython(APP_KEY, access_token=ACCESS_TOKEN)

print("The authors of the 20 most popular tweets about python")
results = twtr.cursor(twtr.search, q='python', result_type='popular')
cnt = 20
for result in results:
    print(result[u'user'][u'screen_name'])
    cnt -= 1
    if cnt < 0:
        break

print("the location and the number of followers of Distributed Algorithms CDT (EPSRC) Liverpool")
res = twtr.show_user(screen_name='@DACDTUoL')
print('location: ', res[u'location'])
print('number of followers: ', res['followers_count'])
followers = twtr.get_followers_ids(screen_name="@DACDTUoL")
for follower_id in followers['ids']:
    print("User with ID %s is following @DACDTUoL " % follower_id)

print("5 recent tweets about liverpool")
res = twtr.search(q='#Liverpool', count=5)
for t in res['statuses']:
    print("Text of the tweet:", t[u'text'])


def generate_network(list_mentions):
    DG = nx.DiGraph()
    for l in list_mentions:
        if len(l) < 2:
            continue
        for n in l[1:]:
            if not DG.has_edge(l[0], n):
                DG.add_edge(l[0], n, weight=1.0)
            else:
                DG[l[0]][n]['weight'] += 1.0
    return DG


print("extracting users and mentions for 30 tweets about elections")
res = twtr.search(q='#elections', count=30)

list_users = {}
list_mentions = []
for t in res['statuses']:
    list_unique_ids = []
    print("User Screen Name and Id:", (t[u'user'][u'screen_name'], t[u'user'][u'id_str']))
    list_unique_ids.append(t[u'user'][u'id_str'])
    if t[u'user'][u'id_str'] not in list_users:
        list_users[t[u'user'][u'id_str']] = t[u'user'][u'screen_name']
    print("List of Mentions:")
    for m in t[u'entities'][u'user_mentions']:
        if m['id_str'] != t[u'user'][u'id_str']:
            list_unique_ids.append(m['id_str'])
            if m['id_str'] not in list_users:
                list_users[m['id_str']] = m[u'screen_name']
        print((m[u'screen_name'], m['id_str']))
    print(list_unique_ids)
    list_mentions.append(list_unique_ids)

net_mentions = generate_network(list_mentions)

# Adding a central node so the graph is connected
net_mentions.add_node("ego")
for n in net_mentions.nodes:
    net_mentions.add_edge(n, "ego", weight=1.0)

# Plotting the network
plo = nx.spring_layout(net_mentions)
plt.style.use('ggplot')
nodes = nx.draw_networkx_nodes(net_mentions, plo, alpha=0.8)
nodes.set_edgecolor('k')
nx.draw_networkx_labels(net_mentions, plo, font_size=8)
nx.draw_networkx_edges(net_mentions, plo, width=1.0, alpha=0.2)
plt.savefig('net_mentions.png', dpi=600)
plt.show()

print("Total number of nodes: ", int(net_mentions.number_of_nodes()))
print("Total number of edges: ", int(net_mentions.number_of_edges()))
print("Degree for all nodes: ", dict(net_mentions.degree()))

# Save degree (mention count) per user to CSV
degree_dict = dict(net_mentions.degree())
degree_df = pd.DataFrame(list(degree_dict.items()), columns=['user_id', 'degree'])
degree_df = degree_df.sort_values('degree', ascending=False)
degree_df.to_csv('mention_frequencies.csv', index=False)
