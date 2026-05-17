from fasthtml.common import *
import markdown
import datetime

def Card(title,content,likes,card_id,date,version=0,action_text="❤️",expanded=False):
    "A card showing notebook info with enhanced styling"
    #bg_colors=['Tomato','Orange','DodgerBlue','MediumSeaGreen','Gray','SlateBlue','Violet','LightGray']
    bg_colors=['rgba(255, 99, 71,0.5)','rgba(55, 165, 0,0.5)','rgba(30, 144, 255,0.5)','rgba(60, 179, 113,0.5)','rgba(106, 90, 205,0.5)','rgba(27, 0,255,0.5)']
    bg_colors_dark=['rgba(255, 99, 71,0.1)','rgba(55, 165, 0,0.1)','rgba(30, 144, 255,0.1)','rgba(60, 179, 113,0.1)','rgba(106, 90, 205,0.1)','rgba(27, 0,255,0.1)']
    
    if version>=len(bg_colors):
        version = version - len(bg_colors)
    style_description="""
            border: 0px solid """+bg_colors[version]+ """;
            padding: 20px;
            margin: 30px;
            border-radius: 20px;
            max-width:75%;
            min-width:75%;
            background-color: light-dark("""+bg_colors[version]+""","""+bg_colors_dark[version]+"""); opacity: 1;
            box-shadow: 0 2px 4px light-dark(rgba(0,0,0,0.05), rgba(0,0,0,0.2));
            transition: all 0.2s ease;
            #cursor: pointer;
        """
    return Div(Div(
        H3(title),
        P(content),
        H4(expanded*"+"+(1-expanded)*"-",style="cursor: pointer;",hx_get=f'/toggle/{card_id}',hx_swap="outerHTML show:top",hx_target=f'post_{card_id}', target_id=f'post_{card_id}'),
        Grid(
            Grid(
                Div(action_text,style="width:20px;cursor: pointer;",hx_get=f'/like/{card_id}',hx_swap="outerHTML",target_id=f'post_{card_id}'),
                Div(likes,style="width:50px"),
                style="display: flex; align-items: left;"
            ),
            Div(date, style="width:100%;text-align: right;"),
            style="display: flex; align-items: center; justify-content: space-between;"
            ),
            style=style_description,
    ),style="""display: flex;
    align-items: center;
    justify-content: center;""",id=f'post_{card_id}')

def render(Post):
    if Post.title!="Draft":
        return Card(Post.title,NotStr(markdown.markdown(Post.displayed_text,output_format='html')),Post.likes,date=Post.date,version=Post.version,card_id=Post.id,expanded=Post.full_text!=Post.displayed_text)
    else:
        return 
app, rt, posts, Post= fast_app('data/posts.db',
    id=int, title=str, abstract=str, full_text=str,displayed_text=str,likes=int,version=int,date=datetime.date, pk='id',
live=true,render=render)

@rt("/")
def get():
    i=0
    for post in posts():
        #post.likes=0
        #post.version=i
        i=i+1
        if i>6:
            i=0
        post.displayed_text=post.abstract
        post.title="Markdown guide"
        post.abstract="""
A short introduction to Markdown.

This article will teach you the basics of markdown, like: formating headers and subheaders, formatting of ordered and unordered lists, code blocks, and basic text styleing.

I *hope* **it** ***is*** usefull.
        """
        post.full_text='''
A short introduction to Markdown.

This article will teach you the basics of markdown, like: formating headers and subheaders, formatting of ordered and unordered lists, code blocks, and basic text styleing.

I *hope* **it** ***is*** usefull.
#Header

        # Header

 
##Sub header

        ##Sub header
       
Paragraph. Two spaces and line break will result in a  
line break. Single space and linebreak doesn't 
do anything. Two linebreaks will give you a new

paragraph. *italic* **bold** ***both***
        
        Paragraph. Two spaces and line break will result in a  
        line break. Single space and linebreak doesn't 
        do anything. Two linebreaks will give you a new
         
        paragraph. *italic* **bold** ***both***

- un
- ordered
- list

        - un
        - ordered
        - list

        you need text in between lists or they will be merged.

 
you need text in between lists or they will be merged.
           
1. an
2. ordered
3. list

        1. an
        2. ordered
        3. list

------------

        ------------


'''
        #posts.update(post)

    return Title("Eriks blog"),Main(
        Div(H1("Eriks Blog",style="margin-left: 12.5%;")),
        *sorted(posts(), key=lambda x: x.date, reverse=True),
    )

@rt("/toggle/{pid}")
def get(pid:int):
    post=posts[pid]
    print(post)
    if post.displayed_text==post.abstract:
        post.displayed_text=post.full_text
    else:
        post.displayed_text=post.abstract
    posts.update(post)
    return posts.update(post)

@rt("/like/{pid}")
def get(pid:int):
    post=posts[pid]
    print(post)
    post.likes=post.likes+1
    posts.update(post)
    return posts.update(post)

@rt("/admin/")
def get():
    post_items = []
    for post in sorted(posts(), key=lambda x: x.date, reverse=True):
        if post.id is not None:  # Ensure post has an ID
            post_items.append(Li(f"{post.id}: {post.title} {post.date}  ",A("edit", href=f"/edit/{post.id}")," ",A("delete", hx_delete=f"/delete/{post.id}")))

    return Title("Admin"), Main(
        Div(
            H1("Post Management"),
            Ul(*post_items),
            P(A("Add new post",hx_get="/new_post"))
        )
    )
    

@rt("/edit")
@rt("/edit/{pid}")
def edit(pid:int):
    post = posts[pid]
    return Title("Edit Post"), Main(
        Form(
            Input(type="text", name="title", value=post.title, placeholder=post.title,),
            Textarea(post.abstract,name="abstract", value=post.abstract,style="height:200px"),
            Textarea(post.full_text,name="full_text", value=post.full_text,style="height:400px"),
            P("Version"),
            Input(name="version", value=post.version,type="number"),
            P("Likes"),
            Input(name="likes", value=post.likes,type="number"),
            P("Date"),
            Input(name="date", value=post.date,type="date"),
            Input(type="submit", value="Save", hx_post="/save/", hx_include="this, [name='id']", hx_swap="outerHTML"),
            Input(type="hidden", name="id", value=post.id if post.id else ""),
            A("Delete", href=f"/delete/{post.id}", hx_delete=f"/delete/{post.id}", hx_swap="outerHTML") if post.id else "",
            hx_target="main"
        ),
    )

@rt("/save/", methods="POST")
def save(title: str, abstract: str, full_text: str,likes: int, version: int, date:datetime.date,id: int = None):
    post = posts[id]
    post.title = title
    post.abstract = abstract
    post.full_text = full_text
    post.displayed_text=abstract
    post.date =date
    post.likes = likes
    post.version = version
    posts.update(post)
    return Redirect("/admin/")

@rt("/delete/{pid}", methods="DELETE")
def delete(pid: int):
    posts.delete(pid)
    return Redirect("/admin/")

@rt("/new_post/")
def get():
    post=Post(title="Draft",abstract="Abstract goes here",full_text="Full text",displayed_text="abstract",date=datetime.date.today(),version=0,likes=0)
    posts.insert(post)
    return Redirect("/admin/")

serve()
