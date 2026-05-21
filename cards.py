def create_action_card(disabled=False):
    """
    Returns the JSON dictionary for the Teams Adaptive Card.
    This card contains radio buttons (Input.ChoiceSet) to enforce Action Point selection.
    If disabled=True, the submit button is removed.
    """
    card = {
      "$schema": "http://adaptivecards.io/schemas/adaptive-card.json",
      "type": "AdaptiveCard",
      "version": "1.2",
      "body": [
        {
          "type": "TextBlock",
          "text": "Action Points Required",
          "weight": "Bolder",
          "size": "Medium",
          "color": "Warning"
        },
        {
          "type": "TextBlock",
          "text": "Please select the required action for this store before closing the chat:",
          "wrap": True
        },
        {
          "type": "Input.ChoiceSet",
          "id": "action_point",
          "style": "expanded",  # 'expanded' combined with 'isMultiSelect' makes it render as checkboxes
          "isMultiSelect": True,
          "choices": [
            {
              "title": "Escalate to Regional Manager",
              "value": "escalate"
            },
            {
              "title": "Schedule Store Maintenance",
              "value": "maintenance"
            },
            {
              "title": "Request Inventory Audit",
              "value": "inventory"
            },
            {
              "title": "Other",
              "value": "other"
            }
          ]
        },
        {
          "type": "Input.Text",
          "id": "other_action_text",
          "placeholder": "If 'Other' or additional details, please describe here (optional)",
          "isMultiline": True,
          "maxLength": 500
        }
      ]
    }
    
    if not disabled:
        card["actions"] = [
            {
              "type": "Action.Submit",
              "title": "Submit Action"
            }
        ]
        
    return card
